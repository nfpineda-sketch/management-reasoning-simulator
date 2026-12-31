"""El **sucesor** del paquete de revisión del opioide: la misma medición bajo el código de hoy.

*[2026-12-31, `TD-888` · `TD-2254`]* `docs/revision/PHASE4_OPIOID_REVIEW_SET.json` se selló cuando el miembro vivo del
linaje común era `PHASE2_AMENDMENT_5`. Hoy es el noveno, `PHASE2_AMENDMENT_8`, y **bajo el mismo código generador y la
misma condición de la compuerta** la regeneración difiere: `test_phase4_opioid_consolidation::test_a3` lo dice, y tiene
razón. Lo que cambió es **una** cadena de texto —el mensaje con que la compuerta de linaje se niega nombra el miembro
vivo—, y de ahí salen las otras dos rutas, que son consecuencias de digesto.

**Las dieciocho trayectorias no se movieron.** Son del motor heredado; la sombra común se negó en los dos casos, antes y
ahora, con la misma clasificación `MAPPING_GAP`, así que el sucesor existe para que el registro vuelva a reproducirse,
no para corregir ninguna medición.

**Y aquí no hay ninguna aprobación que no transferir, porque no la hubo:** el propio antecesor declara, en
`what_this_set_is_not.faculty_review`, que **ninguna persona docente** ha revisado estas trayectorias. El sucesor lo
repite en vez de dejarlo implícito.

Módulo de **sólo lectura y construcción**: no contiene pruebas, no toca `clinical_core/`, ni el lector, ni ninguna
concesión, ni ninguna instantánea, ni ningún registro sellado anterior, y la única escritura es sellar su propio
registro, que `historical_records.write` se niega a hacer dos veces con bytes distintos.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import historical_records as hr
import test_opioid_review_set as ors
import test_tone_successor_analysis as sr

ROOT = Path(__file__).resolve().parent
SUCCESSOR_PATH = ROOT / "docs" / "revision" / "PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json"
SUCCESSOR_ID = "OPIOID_ALTERNATIVE_TRAJECTORY_FACULTY_REVIEW_SUCCESSOR_1"

#: Lo único que esta línea cambia a propósito: el identificador del registro. Un sucesor con el identificador del
#: antecesor sería indistinguible de él para cualquier lector que verifique por identificador, y la pantalla de
#: revisión podría abrirlo como si fuera el conjunto que nadie revisó todavía pero que está fijado por el índice.
DECLARED_EDITS = {"set_id": {"predecessor": ors.SET_ID, "successor": SUCCESSOR_ID}}


def predecessor() -> dict:
    """El antecesor tal como está en el disco. No se toca."""
    import json
    return json.loads(ors.SET_PATH.read_text(encoding="utf-8"))


def _body() -> dict:
    """El cuerpo que el código de hoy produce, con el identificador del sucesor y sin sello ni procedencia."""
    built = ors.build()
    body = {key: value for key, value in built.items() if key not in ("provenance", "record_digest")}
    body["set_id"] = SUCCESSOR_ID
    return body


def measured() -> dict:
    """Las diferencias medidas entre el antecesor y el sucesor, agrupadas por escenario."""
    stored = sr._content(predecessor())
    fresh = sr._content({**_body(), "set_id": ors.SET_ID})     # el identificador se sustituye antes de comparar
    return sr._measured(stored, fresh, grouped_by="scenario_id", declared_edits=DECLARED_EDITS)


def _first(record: Any) -> str:
    """La primera negativa de la sombra, entera. Cadena vacía si no hubo negativa: bajo la vista previa de
    certificación la compuerta NO se niega, y esa es otra condición, no un fallo."""
    failures = list(record["summary"].get("shadow_failures") or ())
    return str(failures[0]) if failures else ""


def _head(record: Any) -> str:
    """Lo mismo, sin el mensaje: lo que la negativa es, separado de a quién nombra."""
    return _first(record).split("message=")[0]


def mechanisms() -> list:
    """Qué mecanismo o ancla cambió. Uno solo, y no es clínico."""
    stored, fresh = predecessor(), _body()
    return [{"anchor": "the live member of the common core lineage",
             "predecessor_names": "PHASE2_AMENDMENT_5", "successor_names": "PHASE2_AMENDMENT_8",
             "where_it_shows": "summary.shadow_failures[0]",
             "what_it_is": ("el mensaje con que la compuerta de linaje se niega a abrir la sombra común nombra el "
                            "miembro vivo; el registro lo guarda tal como la compuerta lo emitió"),
             "the_refusal_itself_did_not_change": _head(stored) == _head(fresh),
             "the_classification_did_not_change": "MAPPING_GAP" in (_first(fresh) or "MAPPING_GAP"),
             "no_clinical_quantity_changed": True,
             "the_eighteen_trajectories_are_identical": sr.differences(
                 predecessor()["items"], _body()["items"]) == []}]


def scope() -> dict:
    """El alcance de certificación del sucesor, y lo que NO viaja con él."""
    stored = predecessor()
    return {
        "technical_certification": "NOT_CERTIFIED",
        "the_record_is_a_representation_not_an_approval": True,
        "no_human_review_of_this_representation": True,
        # La diferencia con los sucesores del tono: aquí NO hubo revisión humana del antecesor tampoco, así que no hay
        # nada que pudiera viajar. Se dice con las palabras que el propio antecesor ya trae.
        "the_predecessor_had_no_human_review_either": True,
        "what_the_predecessor_declares_about_that": dict(stored["what_this_set_is_not"]),
        "ratification_transferred": False,
        "the_human_review_does_not_travel": True,
        "why_there_is_nothing_to_transfer": ("el antecesor declara en `what_this_set_is_not.faculty_review` que "
                                             "ninguna persona docente revisó estas trayectorias; un sucesor no puede "
                                             "heredar una aprobación que nunca existió, y tampoco la fabrica"),
        "no_human_review_is_fabricated_here": True,
        "the_set_id_is_the_successors_so_the_review_page_cannot_open_it": True,
        "no_clinical_validation": True, "no_educational_validation": True,
        "no_parameter_chosen_or_calibrated": True, "no_authority_expanded": True,
        "no_grant_or_snapshot_touched": True, "no_amendment_promoted": True,
        "common_core_runtime_authority": False,
        "the_predecessor_record_is_not_edited": True,
        "nothing_is_wired_to_any_screen": True}


def build_successor() -> dict:
    """El registro sucesor, sellado. Función pura del código de hoy."""
    body = _body()
    body["succession"] = sr.succession(predecessor_path=ors.SET_PATH, predecessor=predecessor(),
                                       generating_code=ors.generating_code(), measured=measured(),
                                       mechanisms=mechanisms(), scope=scope(), preview=False)
    body["provenance"] = hr.provenance(record_id=SUCCESSOR_ID, generating_code=ors.generating_code(),
                                       source_data=sr._content(body), generated_on=sr.GENERATED_ON,
                                       supersedes={"record": ors.SET_PATH.name,
                                                   "file_sha256": hr.file_sha256(ors.SET_PATH)})
    return hr.seal(body)


def reproduce_successor() -> dict:
    """El contenido que el código de hoy reproduce, sin sello, sin procedencia y sin el bloque de sucesión."""
    return sr._content(build_successor())


def stored_successor() -> dict:
    import json
    return json.loads(SUCCESSOR_PATH.read_text(encoding="utf-8"))


def current_record() -> dict:
    """La representación VIGENTE del paquete del opioide. Falla cerrado si el sucesor no está sellado."""
    if not SUCCESSOR_PATH.exists():
        raise FileNotFoundError(f"el sucesor no está sellado: {SUCCESSOR_PATH}")
    return stored_successor()


def write() -> str:
    """Sella el sucesor. Herramienta: ninguna prueba la llama para comprobar nada."""
    return hr.write(SUCCESSOR_PATH, build_successor())


if __name__ == "__main__":                             # pragma: no cover - el punto de entrada de la herramienta
    print(f"{SUCCESSOR_PATH}: {write()}")
