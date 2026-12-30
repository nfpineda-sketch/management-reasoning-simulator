"""P10-TP: el PAQUETE ÚNICO DE TRAYECTORIAS PARA REVISIÓN HUMANA (cuarto entregable del hito del mandato del 2026-12-29, punto 11).

QUÉ ES. Un **índice** y un **conjunto** para el entorno docente de revisión que ya existe, no otra infraestructura y no otra
fisiología. El paquete **no genera ninguna trayectoria**: lee las que ya están selladas en ``docs/revision/``, las nombra por
archivo, digesto y escenario, declara su procedencia y las agrupa por la **decisión clínica** que informan.

QUÉ NO HACE. No corre fisiología, no importa ``clinical_core`` ni ningún paquete de sólo desarrollo, no vuelve a generar ni
reescribe ningún registro sellado, no recalcula ningún digesto histórico como propio, no ordena por ninguna puntuación, no
concede autoridad (``COMMON_CORE_RUNTIME_AUTHORITY`` sigue en ``False``), no cambia lo que ve el residente y no usa IA ni red.

LAS DOS REGLAS QUE PROTEGEN EL PAQUETE, y que fallan cerrado:

1. una trayectoria **sin procedencia declarada no entra** (``index.admission_problems``);
2. dos **candidatos distintos no se mezclan** en un mismo conjunto de revisión (``index.admission_problems``).

Sin ellas el paquete no protegería nada, así que cada una tiene su control negativo y su control positivo en
``test_trajectory_package.py``.
"""

from __future__ import annotations

import os
from typing import Any, Mapping

#: La bandera del operador. Sólo del entorno del PROCESO: nombrada en un Secret de Streamlit, se niega.
FLAG = "MRS_TRAJECTORY_PACKAGE"
MODE_ON = "on"
FACULTY_ROLES = ("faculty", "admin")
#: Dónde quedan las respuestas de la revisión. Ruta absoluta, fuera del repositorio, escribible.
STORE_FLAG = "MRS_TRAJECTORY_PACKAGE_STORE"

#: Las cinco banderas que abren o configuran la AUTORIDAD viva. Ninguna puede estar nombrada en este proceso: el paquete
#: dibuja material ALMACENADO y no es un camino hacia la autoridad.
AUTHORITY_FLAGS = ("MRS_PHASE3_AUTHORITY", "MRS_PHASE3_AUTHORITY_SNAPSHOT", "MRS_PHASE3_AUTHORITY_TONE_SNAPSHOT",
                   "MRS_PHASE3_AUTHORITY_ENVIRONMENT", "MRS_PHASE3_AUTHORITY_STORE")
#: Las otras páginas docentes y el piloto. Un proceso corre una, porque cada una sustituye el tablero de la cuenta.
OTHER_ENVIRONMENTS = ("MRS_FACULTY_DEVELOPMENT_REVIEW", "MRS_PHASE3_GI_PILOT", "MRS_CURRICULUM_CANDIDATE_REVIEW",
                      "MRS_CANDIDATE_LAB")
#: El piloto con residentes, que sigue pospuesto.
PILOT_FLAGS = ("MRS_PILOT", "MRS_PILOT_RESIDENTS")
#: La vista previa de certificación. No es un interruptor de producción, y por eso no corre en este proceso.
CERTIFICATION_PREVIEW_FLAG = "MRS_CORE_CERTIFICATION_PREVIEW"

#: Cada condición, en el orden en que el rechazo las enumera. `faculty_role` es la única sobre la CUENTA.
CONDITIONS = ("process_flag", "not_in_secrets", "no_authority_flag", "no_other_environment", "no_pilot",
              "not_certification_preview", "store", "package", "accounts", "faculty_role", "not_streamlit_cloud")
CONFIGURATION_CONDITIONS = tuple(name for name in CONDITIONS if name != "faculty_role")

BANNER = ("TRAJECTORY REVIEW PACKAGE · faculty-only development environment · every trajectory below was produced by a "
          "CANDIDATE common core that is not certified, not clinically validated and not approved for residents. Not a "
          "resident pilot, not production, not an authority, not an assessment and not a score.")
GENERIC_REFUSAL = "This is a faculty development environment. It is not available to this account."
NOT_AN_AUTHORITY = ("Nothing on this page runs a physiology, writes a patient's live observable or opens any authority. "
                    "COMMON_CORE_RUNTIME_AUTHORITY is False and this environment refuses to run in a process that names "
                    "any authority flag.")


class PackageRefusedConfiguration(RuntimeError):
    """Una configuración que no cumple las once condiciones. El paquete no se ofrece a medias."""


def _in_secrets(st: Any, name: str) -> bool:
    """Si la bandera se nombró en los Secrets de Streamlit en vez del entorno del proceso. Ilegible -> se niega."""
    try:
        return name in st.secrets
    except Exception:
        return False


def _on_cloud() -> bool:
    try:
        from account_portal import _on_streamlit_cloud
        return bool(_on_streamlit_cloud())
    except Exception:
        return True            # no se puede saber: Streamlit Community Cloud se niega, y un «no sé» es un no


def _store_problem(raw: str) -> str | None:
    """Por qué la ruta nombrada para las respuestas no sirve, o `None` cuando sirve. Nunca lanza, nunca crea nada."""
    import os.path
    if not raw:
        return f"{STORE_FLAG} is not named: the reviewer's answers have nowhere to be kept"
    if not os.path.isabs(raw):
        return f"{STORE_FLAG} must be an absolute path; it is {raw!r}"
    repository = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        resolved = os.path.realpath(raw)
    except Exception:                                                  # pragma: no cover - una ruta irresoluble
        return f"{STORE_FLAG} cannot be resolved: {raw!r}"
    if resolved == repository or resolved.startswith(repository + os.sep):
        return f"{STORE_FLAG} is inside the repository ({raw!r}): the answers are kept outside it"
    if not os.path.isdir(resolved):
        return f"{STORE_FLAG} is not an existing directory: {raw!r}"
    if not os.access(resolved, os.W_OK):
        return f"{STORE_FLAG} is not writable: {raw!r}"
    return None


def decide(environ: Mapping[str, str] | None = None, *, accounts: bool = False, role: str | None = None,
           on_cloud: bool = False, in_secrets: bool = False, package: Mapping | None = None) -> dict:
    """La decisión para UNA sesión de este proceso. Nunca lanza. No pedida -> una consulta del entorno y nada más."""
    live = os.environ if environ is None else environ
    record = {"record_type": "TRAJECTORY_REVIEW_PACKAGE_MODE", "flag": FLAG, "requested": False, "enabled": False,
              "conditions": {}, "problems": [], "role": role, "access": "NOT_REQUESTED",
              "configuration_complete": False}
    raw = str(live.get(FLAG, "") or "").strip()
    if not raw:
        return record
    record["requested"] = True
    authority = sorted(name for name in AUTHORITY_FLAGS if str(live.get(name, "") or "").strip())
    others = sorted(name for name in OTHER_ENVIRONMENTS if str(live.get(name, "") or "").strip())
    pilots = sorted(name for name in PILOT_FLAGS if str(live.get(name, "") or "").strip())
    store = _store_problem(str(live.get(STORE_FLAG, "") or "").strip())
    if package is None:
        from . import review
        package = review.load()
    conditions = {
        "process_flag": raw == MODE_ON,
        "not_in_secrets": not bool(in_secrets),
        "no_authority_flag": not authority,
        "no_other_environment": not others,
        "no_pilot": not pilots,
        "not_certification_preview": not str(live.get(CERTIFICATION_PREVIEW_FLAG, "") or "").strip(),
        "store": store is None,
        "package": bool(package.get("ok")),
        "accounts": bool(accounts),
        "faculty_role": str(role or "") in FACULTY_ROLES,
        "not_streamlit_cloud": not bool(on_cloud),
    }
    problems = {
        "process_flag": f"{FLAG} must be exactly {MODE_ON!r} in the process environment; it is {raw!r}",
        "not_in_secrets": f"{FLAG} was named in Streamlit Secrets; this environment is named by the operator's process environment and nowhere else",
        "no_authority_flag": ("an authority flag is named in this process (" + ", ".join(authority) + "): the package draws stored material and is not a route to the live authority"),
        "no_other_environment": ("another faculty or pilot environment is named in this process (" + ", ".join(others) + "): one process runs one of them"),
        "no_pilot": ("the resident pilot is named in this process (" + ", ".join(pilots) + "): the pilot is postponed and this package is isolated from it"),
        "not_certification_preview": (f"{CERTIFICATION_PREVIEW_FLAG} is named in this process: a certification preview is not a production switch"),
        "store": str(store),
        "package": "the sealed package record does not verify: " + "; ".join(str(problem) for problem in (package.get("problems") or ())[:3]),
        "accounts": "individual accounts are not enabled: faculty-only access cannot be enforced behind a shared password",
        "faculty_role": "the signed-in account is not a faculty or administrator account",
        "not_streamlit_cloud": "Streamlit Community Cloud is refused: its instances are not under this operator's control",
    }
    record["conditions"] = conditions
    record["problems"] = [f"{name}: {problems[name]}" for name in CONDITIONS if not conditions[name]]
    record["configuration_complete"] = all(conditions[name] for name in CONFIGURATION_CONDITIONS)
    record["enabled"] = all(conditions.values())
    record["access"] = "GRANTED" if record["enabled"] else "REFUSED"
    record["store_path"] = str(live.get(STORE_FLAG, "") or "").strip() if conditions["store"] else None
    return record
