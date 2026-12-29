"""Condición 3 del punto 5: **identificar inequívocamente el candidato y sus parámetros**.

Nada de esto se declara aquí: todo se **lee** de la corrida que acaba de ocurrir y de los registros que ya existen.

  * la versión y el digesto del núcleo vivo, del expediente que la propia sesión de sombra construyó;
  * su **estado de certificación**, leído de su propio registro en `docs/revision/`, con lo que ese registro dice
    que **no** reclama: un candidato que dice `CANDIDATE` lo dice aquí, en la cabecera, y no en una nota al pie;
  * las dos identidades del cierre histórico, el digesto de la capa de la Fase 3, la versión del módulo y la del
    adaptador registrado;
  * el **punto de parámetros** con su procedencia línea por línea, tal como el adaptador la declara;
  * los campos del **perfil** con su valor, enumerados por `dataclasses.fields` sin importar el núcleo;
  * las **anclas de llegada** del caso, con las que el núcleo arranca.

LO QUE ESTA CAPA NO PUEDE DECIR, Y LO DICE. El estado de aprobación **por magnitud** vive en
`clinical_core.calibration.REGISTRY`, que este paquete no importa (importarlo sería un cruce nuevo hacia el núcleo
que la guarda de aislamiento prohíbe). De modo que el laboratorio publica el **valor** de cada parámetro, que es lo
que hace falta para reproducir la corrida, y **declara** que no publica su estado de aprobación. Ningún parámetro
de este laboratorio está aprobado clínicamente, y eso vale para los 78.
"""
from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any

#: Dónde vive el registro de cada miembro del linaje. Se lee como archivo: leer un JSON no es un cruce.
REVISION = Path(__file__).resolve().parent.parent / "docs" / "revision"

#: Lo que el laboratorio **no** lee, dicho donde se ve.
NOT_READ_HERE = (
    "clinical_core.calibration.REGISTRY: the per-magnitude approval status. This package does not import the core "
    "(the isolation guard forbids a new crossing), so it publishes each parameter's VALUE -- which is what "
    "reproduces the run -- and not its approval status. No magnitude of this lab is clinically approved.",
)


def lineage_record(version_id: str) -> dict:
    """El registro del miembro del linaje que corrió, o por qué no se pudo leer. Nunca lanza."""
    path = REVISION / f"{version_id}.json"
    if not path.exists():
        return {"version_id": version_id, "record": None, "status": "NO_RECORD_IN_THE_REPOSITORY",
                "why": f"docs/revision/{version_id}.json does not exist"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:                       # un registro ilegible se dice, no se supone certificado
        return {"version_id": version_id, "record": f"docs/revision/{version_id}.json", "status": "UNREADABLE",
                "why": f"{type(error).__name__}"}
    certification = data.get("certification") if isinstance(data.get("certification"), dict) else {}
    return {
        "version_id": version_id,
        "record": f"docs/revision/{version_id}.json",
        "status": str(certification.get("status") or "NOT_STATED"),
        "certification_note": str(certification.get("note") or ""),
        "candidate_commit": certification.get("candidate_commit"),
        "certified_core_digest": certification.get("certified_core_digest"),
        "magnitudes_introduced": list(data.get("magnitudes_introduced") or ()),
        "not_claimed": list(data.get("not_claimed") or ()),
        "parent": data.get("parent"),
    }


def _fields(obj: Any) -> dict:
    """Los campos de un `dataclass` y su valor, como texto cuando no es un número. Sin importar quién lo definió."""
    if obj is None or not dataclasses.is_dataclass(obj):
        return {}
    out: dict = {}
    for field in dataclasses.fields(obj):
        value = getattr(obj, field.name, None)
        if isinstance(value, bool) or value is None or isinstance(value, (int, float, str)):
            out[field.name] = value
        elif dataclasses.is_dataclass(value):
            out[field.name] = {"dataclass": type(value).__name__, **_fields(value)}
        else:
            out[field.name] = repr(value)
    return out


def candidate(shadow: Any) -> dict:
    """La identidad completa del candidato que acaba de correr, leída de su propia sesión de sombra.

    `shadow` es el objeto que `pilot_acceptance.Encounter` abrió (`enc.shadow`). Se lee por atributo y por su
    expediente: este módulo no importa la capa de la Fase 3 ni el núcleo.
    """
    record = {} if shadow is None else dict(shadow.record())
    versions = dict(record.get("versions") or {})
    version_id = str(versions.get("core_version") or "UNKNOWN")
    runner = getattr(shadow, "runner", None)
    snapshot = getattr(runner, "snapshot_", None)
    profile = getattr(runner, "profile", None)
    anchors = getattr(runner, "anchors", None)
    lineage = lineage_record(version_id)
    parameters = _fields(profile)
    return {
        "record_type": "CANDIDATE_PHYSIOLOGY_LAB_IDENTITY",
        # -- quién es el candidato ------------------------------------------------------------------------
        "core_version": version_id,
        "core_digest": versions.get("core_digest"),
        "core_certification_status": lineage["status"],
        "lineage": lineage,
        "phase2_closure_head": versions.get("phase2_closure_head"),
        "phase2_closure_digest": versions.get("phase2_digest"),
        "closure_guard_digest": versions.get("closure_guard_digest"),
        "phase3_layer_digest": versions.get("phase3_layer_digest"),
        "phase3_module": versions.get("phase3_module"),
        "adapter": versions.get("adapter"),
        # -- con qué parámetros ---------------------------------------------------------------------------
        "parameter_snapshot": record.get("parameter_snapshot"),
        "parameter_snapshot_id": None if snapshot is None else getattr(snapshot, "id", None),
        "parameter_point": None if snapshot is None else getattr(snapshot, "point", None),
        "parameter_provenance": [] if snapshot is None else list(getattr(snapshot, "provenance", ()) or ()),
        "profile_type": None if profile is None else type(profile).__name__,
        "profile_field_count": len(parameters),
        "profile": parameters,
        "arrival_anchors": _fields(anchors),
        # -- y qué NO es ------------------------------------------------------------------------------------
        "runtime_authority": record.get("runtime_authority"),
        "common_core_runtime_authority": record.get("common_core_runtime_authority"),
        "not_read_here": list(NOT_READ_HERE),
        "not_claimed": ["technical certification of the live core" if lineage["status"] != "CERTIFIED" else
                        "nothing about certification: the live core's record says CERTIFIED",
                        "clinical validation", "educational validation", "an approved magnitude",
                        "runtime authority", "anything a resident may see"],
    }


def identity_problems(identity: Any) -> list:
    """Por qué esta identidad no sirve para rotular una trayectoria. Vacío = sirve. Cada motivo basta por sí solo."""
    problems: list = []
    if not isinstance(identity, dict):
        return ["the identity is not a record"]
    for key in ("core_version", "core_digest", "phase3_layer_digest", "parameter_snapshot_id"):
        if not identity.get(key):
            problems.append(f"{key} is missing: the candidate that ran cannot be named")
    if identity.get("core_version") == "NOT_IN_THE_LINEAGE":
        problems.append("the live core is not a member of the declared lineage: the run cannot be attributed")
    if identity.get("common_core_runtime_authority") is not False:
        problems.append("the shadow record does not say COMMON_CORE_RUNTIME_AUTHORITY is False")
    if str(identity.get("runtime_authority") or "") != "legacy":
        problems.append("the shadow record does not say the runtime authority is the legacy engine")
    if not identity.get("profile_field_count"):
        problems.append("no parameter of the profile could be read: the run is not reproducible from this record")
    return problems
