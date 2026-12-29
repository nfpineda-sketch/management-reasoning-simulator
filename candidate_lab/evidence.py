"""Condición 7 del punto 5: **conservar la evidencia de cada trayectoria**.

CÓMO SE ESCRIBE. Una sola vez, de forma atómica y **crear-sólo**: archivo temporal en el mismo directorio y
enlace (`os.link`), que falla si el nombre ya existe. Un archivo que ya está se **compara por contenido**, no por
existir: la misma trayectoria escrita dos veces es un acierto, y una distinta con el mismo nombre es un conflicto
que se dice. Es la misma disciplina del paquete de revisión docente (`runtime_faculty_bundle`), escrita aquí para
no importar la capa de la Fase 3.

DÓNDE. Bajo `<almacén>/candidate_lab/trajectories/`, con el almacén nombrado por el operador en
`MRS_CANDIDATE_LAB_STORE`: ruta absoluta, fuera del repositorio y escribible, que es una de las trece condiciones.
Nada se escribe si la configuración no está completa: una lectura **nunca** escribe.

QUÉ NO SE GUARDA. Ningún identificador de una persona real: los casos son sintéticos y el expediente lleva el
identificador del caso del banco y el del encuentro, que son del simulador. Ningún secreto. Ningún puntaje.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Mapping

SUBDIRECTORY = ("candidate_lab", "trajectories")


class EvidenceRefused(RuntimeError):
    """Una escritura que no se puede hacer sin mentir: el almacén no sirve, o el nombre ya es de otra trayectoria."""


def digest_of(dossier: Mapping) -> str:
    """El identificador determinista de un expediente: el digesto de su contenido, sin la hora de nadie."""
    payload = json.dumps(dossier, sort_keys=True, default=str, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def directory(store: str | None) -> Path:
    """El directorio de las trayectorias, creado si hace falta. Un almacén que no sirve se niega."""
    raw = str(store or "").strip()
    if not raw or not os.path.isabs(raw):
        raise EvidenceRefused(f"the evidence store must be an absolute path; it is {raw!r}")
    root = Path(raw)
    if not root.is_dir():
        raise EvidenceRefused(f"the evidence store is not an existing directory: {raw!r}")
    path = root.joinpath(*SUBDIRECTORY)
    try:
        path.mkdir(parents=True, exist_ok=True)
    except Exception as error:
        raise EvidenceRefused(f"the evidence store is not writable: {type(error).__name__}") from error
    return path


def name_of(dossier: Mapping) -> str:
    """El nombre del archivo: el caso, el camino y el digesto. Sin fecha: dos corridas iguales son el mismo archivo."""
    case = "".join(ch for ch in str(dossier.get("case_id") or "unknown") if ch.isalnum() or ch in "_-")
    path_id = "".join(ch for ch in str(dossier.get("path_id") or "interactive") if ch.isalnum() or ch in "_-")
    return f"{case}__{path_id}__{digest_of(dossier)[:16]}.json"


def write(dossier: Mapping, *, store: str | None) -> dict:
    """Escribe el expediente una sola vez. Devuelve dónde quedó y si ya estaba. Nunca sobrescribe.

    `problems` del expediente se guardan **dentro** de él: una trayectoria cuya evidencia no cierra se puede
    escribir —el fallo es evidencia que hay que poder abrir— y queda marcada como no juzgable.
    """
    from . import session as session_module
    problems = session_module.panel_problems(dossier)
    payload = dict(dossier)
    payload["evidence_problems"] = list(problems)
    payload["judgeable"] = not problems
    payload["content_digest"] = digest_of(dossier)
    path = directory(store) / name_of(dossier)
    body = json.dumps(payload, indent=2, sort_keys=True, default=str, ensure_ascii=False) + "\n"
    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if existing == body:
            return {"path": str(path), "written": False, "already_there": True, "same_content": True,
                    "judgeable": payload["judgeable"], "evidence_problems": list(problems)}
        raise EvidenceRefused(f"a different trajectory is already stored under {path.name}")
    temporary = path.with_name(path.name + f".{os.getpid()}.tmp")
    temporary.write_text(body, encoding="utf-8")
    try:
        os.link(temporary, path)                    # crear-sólo: falla si el nombre ya existe
    except FileExistsError:
        temporary.unlink(missing_ok=True)
        existing = path.read_text(encoding="utf-8")
        return {"path": str(path), "written": False, "already_there": True, "same_content": existing == body,
                "judgeable": payload["judgeable"], "evidence_problems": list(problems)}
    finally:
        temporary.unlink(missing_ok=True)
    return {"path": str(path), "written": True, "already_there": False, "same_content": True,
            "judgeable": payload["judgeable"], "evidence_problems": list(problems)}


def read(path: Any) -> dict:
    """Lee un expediente guardado. Una lectura nunca escribe."""
    return json.loads(Path(str(path)).read_text(encoding="utf-8"))


def stored(store: str | None) -> list:
    """Los expedientes que hay, por nombre. Nunca crea el directorio si no está: una lectura no escribe."""
    raw = str(store or "").strip()
    if not raw or not os.path.isabs(raw):
        return []
    path = Path(raw).joinpath(*SUBDIRECTORY)
    if not path.is_dir():
        return []
    return sorted(str(item) for item in path.glob("*.json"))
