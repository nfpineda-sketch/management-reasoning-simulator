"""La lectura sellada del anclaje, del lado de la aplicación (`TD-501`).

Este módulo **sólo lee un archivo JSON**. No importa el núcleo común, no importa el paquete de sólo desarrollo y
no calcula nada: por eso la pantalla del taller puede usarlo sin deshacer el corte de aislamiento de `TD-493`.
Los nombres de esos dos paquetes no aparecen aquí a propósito, y una prueba lo exige: lo que no se nombra no se
importa por descuido.

Lo que entrega es una **lectura fechada**: lo que la regla certificada del arribo dijo el día que se selló el
registro, con su fecha y su identificador a la vista. Nunca se presenta como una lectura viva, y si el registro
falta o no se puede leer, el módulo lo dice en vez de inventar un veredicto.
"""
from __future__ import annotations

import json
from pathlib import Path

RECORD_PATH = Path(__file__).resolve().parent / "docs/revision/CASE_WORKSHOP_ANCHORING.json"

#: Lo que se responde cuando el registro no está: ni «se ancla» ni «no se ancla».
NO_RECORD = "the sealed anchoring record is not readable from here"


def _record() -> dict | None:
    try:
        value = json.loads(RECORD_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) and isinstance(value.get("families"), dict) else None


def record_id() -> str | None:
    found = _record()
    return str(found["record_id"]) if found and found.get("record_id") else None


def read_on() -> str | None:
    """La fecha de la lectura, que es la de la procedencia del registro."""
    found = _record()
    provenance = (found or {}).get("provenance") or {}
    return str(provenance["generated_on"]) if provenance.get("generated_on") else None


def verdict_of(family: str, case_id: str) -> dict:
    """Lo que la regla dijo de esa variante, con su fecha. `anchors` queda en `None` si el registro no la tiene."""
    found = _record()
    if found is None:
        return {"anchors": None, "why_it_would_not_anchor": [NO_RECORD], "read_on": None, "record_id": None}
    entry = ((found["families"].get(str(family)) or {}).get(str(case_id)) or None)
    if entry is None:
        return {"anchors": None, "why_it_would_not_anchor": ["the sealed record does not cover this case"],
                "read_on": read_on(), "record_id": record_id()}
    return {"anchors": bool(entry.get("anchors")),
            "why_it_would_not_anchor": [str(item) for item in entry.get("why_it_would_not_anchor") or ()],
            "read_on": read_on(), "record_id": record_id()}


def counts() -> dict:
    found = _record()
    return dict((found or {}).get("counts") or {})
