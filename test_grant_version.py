"""PHASE2_AMENDMENT_5 · la concesión VIGENTE, resuelta desde su propio registro de sucesión.

POR QUÉ EXISTE. Es el mismo problema que `test_core_stage.py` cerró para las etapas del núcleo (TD-185) y la misma
respuesta. Una concesión no se edita nunca: re-ligarla al linaje es emitir una VERSIÓN nueva. Cada vez que eso pasa, las
pruebas que querían decir «la concesión vigente» pero escribieron `GRANT_ID_V6` hay que editarlas una a una, y mientras
no se editen afirman algo FALSO sin fallar: siguen verdes contra una versión que ya nadie abre.

QUÉ RESUELVE, Y CÓMO LO COMPRUEBA. La versión vigente no se lee de una constante y se cree: se resuelve y se verifican
sus vínculos, igual que `_resolve()` hace con la etapa del núcleo. Para que `live(module)` devuelva algo, las cinco
cosas tienen que cumplirse a la vez:

  1. `LIVE_GRANT_ID` nombra una versión REGISTRADA del propio módulo;
  2. NINGUNA versión la supera: no está en `SUPERSEDED`;
  3. TODAS las demás registradas sí están superadas -- hay exactamente una vigente, no dos ni ninguna;
  4. su huella es la que su propia entrada del registro fija, y la constante pública del módulo (cuando la publica)
     nombra esa misma versión;
  5. liga el núcleo VIVO: el `version_id` y el digesto del último miembro de `runtime_shadow.CORE_LINEAGE`.

Si algo de eso no se cumple, `live()` levanta `GrantResolutionError` diciendo cuál, y eso es lo que queremos: una
re-ligación a medias -una versión nueva que nadie declaró superada, una huella sin mover, un digesto que no es el del
núcleo vivo- se vuelve un error ruidoso en vez de una prueba verde contra una concesión muerta.

QUÉ **NO** ES. No es una tautología y no sustituye a nadie. Las pruebas que tienen que afirmar algo de una concesión
HISTÓRICA concreta -- su huella, su digesto, a quién superó, qué abría -- la siguen nombrando por su nombre, porque
con la indirección esa afirmación no diría nada. La lista de las que lo hacen con motivo está en
`test_phase3_grant_supersession.py`, que es el registro de la sucesión y su sitio natural.
"""
from __future__ import annotations

import types

import runtime_shadow as rs


class GrantResolutionError(AssertionError):
    """La versión vigente de una concesión no se pudo resolver, y el mensaje dice por qué."""


def _registered(module) -> dict:
    """Las versiones registradas del módulo, por id, sea cual sea el nombre de su tupla."""
    for name in ("REGISTERED_GRANTS", "REGISTERED_NE_GRANTS"):
        found = getattr(module, name, None)
        if found is not None:
            return {str(dict(item).get("grant_id")): dict(item) for item in found}
    raise GrantResolutionError(f"{module.__name__} publishes no registry of its grant versions")


def live(module) -> types.SimpleNamespace:
    """La versión VIGENTE del módulo, resuelta y con sus cinco vínculos comprobados."""
    registry = _registered(module)
    superseded = {str(key) for key in getattr(module, "SUPERSEDED", {})}
    live_id = getattr(module, "LIVE_GRANT_ID", None)
    if live_id not in registry:
        raise GrantResolutionError(
            f"{module.__name__}.LIVE_GRANT_ID is {live_id!r}, which is not one of its registered versions "
            f"({sorted(registry)})")
    if live_id in superseded:
        raise GrantResolutionError(
            f"{module.__name__} names {live_id!r} as live and also declares it superseded by "
            f"{dict(module.SUPERSEDED[live_id]).get('by')!r}")
    others = set(registry) - {live_id}
    unsuperseded = sorted(others - superseded)
    if unsuperseded:
        raise GrantResolutionError(
            f"{module.__name__} has more than one version nothing supersedes: {[live_id] + unsuperseded}. A rebind "
            f"issues a new version AND declares the one it replaces")
    body = registry[live_id]
    spec = dict(getattr(module, "_SPECS", {}).get(live_id) or {})
    pinned = spec.get("fingerprint")
    if pinned is not None and body.get("fingerprint") != pinned:
        raise GrantResolutionError(f"{live_id} does not carry the fingerprint its own registry entry pins")
    published = getattr(module, "LIVE_GRANT", None)
    if published is not None and dict(published).get("grant_id") != live_id:
        raise GrantResolutionError(
            f"{module.__name__}.LIVE_GRANT is {dict(published).get('grant_id')!r} and LIVE_GRANT_ID is {live_id!r}")
    published_fingerprint = getattr(module, "LIVE_GRANT_FINGERPRINT", None)
    if published_fingerprint is not None and published_fingerprint != body.get("fingerprint"):
        raise GrantResolutionError(f"{module.__name__}.LIVE_GRANT_FINGERPRINT is not {live_id}'s fingerprint")
    member = rs.CORE_LINEAGE[-1]
    lineage = dict(body.get("core_lineage") or {})
    if (lineage.get("version_id"), lineage.get("digest")) != (member.version_id, member.digest):
        raise GrantResolutionError(
            f"{live_id} binds {lineage.get('version_id')!r} ({str(lineage.get('digest'))[:12]}…) and the live common "
            f"core is {member.version_id!r} ({member.digest[:12]}…): the rebind is missing or incomplete")
    return types.SimpleNamespace(id=live_id, grant=registry[live_id], fingerprint=body.get("fingerprint"),
                                 version=body.get("grant_version"), core=(member.version_id, member.digest),
                                 module=module.__name__, registered=sorted(registry), superseded=sorted(superseded))


def pressure() -> types.SimpleNamespace:
    import runtime_pressure_grant as module
    return live(module)


def norepinephrine() -> types.SimpleNamespace:
    import runtime_ne_grant as module
    return live(module)


def chain(module) -> tuple:
    """La CADENA de versiones, de la primera a la vigente, recorrida por los vínculos de sucesión del propio módulo.

    Lo que comprueba, y por eso no es una tautología: hay exactamente UNA raíz (la versión que ninguna otra reemplazó
    al entrar), el recorrido pasa por TODAS las registradas exactamente una vez, termina en la vigente, y el orden es
    el mismo en que el módulo las registra. Con eso, afirmar «el registro es la cadena declarada, en orden, y las
    anteriores son las que eran» deja de costar una edición por enmienda y pasa a ser más fuerte: una versión
    insertada, reordenada o huérfana rompe el recorrido en vez de pasar desapercibida.
    """
    registry = _registered(module)
    superseded = {str(key): str(dict(value).get("by")) for key, value in getattr(module, "SUPERSEDED", {}).items()}
    replaced_by = set(superseded.values())
    roots = [name for name in registry if name not in replaced_by]
    if len(roots) != 1:
        raise GrantResolutionError(f"{module.__name__} has {len(roots)} versions nothing replaced: {sorted(roots)}")
    walk, seen, current = [], set(), roots[0]
    while current is not None:
        if current in seen:
            raise GrantResolutionError(f"{module.__name__}'s succession loops at {current!r}")
        if current not in registry:
            raise GrantResolutionError(f"{module.__name__}'s succession names {current!r}, which is not registered")
        walk.append(current); seen.add(current)
        current = superseded.get(current)
    missing = sorted(set(registry) - seen)
    if missing:
        raise GrantResolutionError(f"{module.__name__} registers versions the succession never reaches: {missing}")
    resolved = live(module)
    if walk[-1] != resolved.id:
        raise GrantResolutionError(f"{module.__name__}'s succession ends at {walk[-1]!r} and the live version is {resolved.id!r}")
    order = [str(dict(item).get("grant_id")) for name in walk for item in _ordered(module) if str(dict(item).get("grant_id")) == name]
    if order != [str(dict(item).get("grant_id")) for item in _ordered(module)]:
        raise GrantResolutionError(f"{module.__name__} registers its versions in an order its succession does not follow")
    return tuple(walk)


def _ordered(module) -> tuple:
    for name in ("REGISTERED_GRANTS", "REGISTERED_NE_GRANTS"):
        found = getattr(module, name, None)
        if found is not None:
            return tuple(found)
    raise GrantResolutionError(f"{module.__name__} publishes no registry of its grant versions")
