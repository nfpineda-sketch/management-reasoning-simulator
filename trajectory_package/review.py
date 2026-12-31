"""P10-TP · La REVISIÓN del paquete: la misma *Faculty Trajectory Review*, sobre otro conjunto almacenado (puro: sin Streamlit, sin motor, sin autoridad, sin núcleo común).

QUÉ SE REUTILIZA, Y ES CASI TODO. El registro de eventos encadenado y bajo `flock`, el bloqueo irreversible de la primera
impresión, el registro atómico de crear-sólo, las cinco preguntas, el juicio global y la prohibición de un segundo registro
vienen de ``faculty_trajectory_review`` y ``faculty_trajectory_rereview`` **sin tocarlas**. Lo único propio es: de dónde salen
los ítems (del registro sellado del paquete y de los conjuntos que nombra), la sexta pregunta —la del significado del manejo,
que es exactamente la que estas trayectorias esperan— y el resumen de la sesión.

QUÉ NO HACE. No genera ni regenera ninguna trayectoria, no recalcula ningún digesto histórico como propio, no abre ninguna
autoridad, no crea ningún intento, no toca la puntuación y no ordena nada por ninguna cifra.

POR QUÉ HAY DOS DIGESTOS POR ÍTEM. ``stored_item_digest`` es el del ítem tal como está sellado, y es el vínculo con la
trayectoria. ``item_digest`` es el de **lo que la persona ve**, que incluye la sexta pregunta: la semántica que el propio
``faculty_trajectory_review`` declara («el digesto de todo lo que se le muestra»). Los dos van en el registro de la revisión.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

import faculty_trajectory_review as ftr
import faculty_trajectory_rereview as rr
import historical_records as hr

from . import census, index

VERSION = "P10-TP-REVIEW"
ROOT = Path(__file__).resolve().parent.parent
SET_ID = index.PACKAGE_ID
RECORD_TYPE = "PHASE10_TRAJECTORY_PACKAGE_REVIEW_RECORD"
SUMMARY_TYPE = "PHASE10_TRAJECTORY_PACKAGE_REVIEW_SESSION_SUMMARY"
SUBDIR, RECORDS_SUBDIR = "trajectory_package", "trajectory_package_reviews"
#: La sexta pregunta, por identificador y sólo del registro que ``faculty_trajectory_review`` ya publica: el significado del
#: manejo. Estas trayectorias traen una categoría propuesta con exactamente esas cuatro palabras, y la revisión existe para
#: juzgarla.
EXTRA_QUESTIONS = ("Q6",)
STATEMENT = index.STATEMENT
#: Los campos de un ítem que esta revisión dibuja. Un ítem al que le falte uno no se ofrece: se informa. Desde `TD-2405`
#: el contrato vive en ``index.DRAWABLE_FIELDS``, porque la ADMISIÓN también lo necesita y no puede importar este módulo
#: (es éste el que importa a ``index``). Es el mismo contrato, leído por los dos y escrito una sola vez.
REQUIRED_FIELDS = index.DRAWABLE_FIELDS
#: Las variables que el panel dibuja, en su orden. Se **leen** del conjunto de origen cuando éste las declara
#: (``shown_variables``), que es el caso del conjunto del opioide: el paquete no reordena ni renombra nada.
FALLBACK_VARIABLES = ({"key": "sbp", "label": "Systolic pressure", "units": "mmHg"},
                      {"key": "map", "label": "Mean arterial pressure", "units": "mmHg"},
                      {"key": "hr", "label": "Heart rate", "units": "/min"},
                      {"key": "respiratory_rate", "label": "Respiratory rate", "units": "/min"},
                      {"key": "spo2", "label": "Oxygen saturation", "units": "%"},
                      {"key": "crt_s", "label": "Capillary refill", "units": "s"})


class PackageRefused(Exception):
    """El paquete no se pudo cargar y no se ofrece nada."""


def _source_problems(file_name: str, pinned: Mapping) -> list:
    """Por qué un conjunto de origen no es el que el paquete selló. Nada se da por bueno por estar almacenado."""
    path = census.REVISION / file_name
    problems = []
    try:
        stored = json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:
        return [f"{file_name}: the source set cannot be read ({type(error).__name__})"]
    if hr.file_sha256(path) != pinned.get("file_sha256"):
        problems.append(f"{file_name}: the source set's bytes are not the ones the package pinned")
    if stored.get("record_digest") != pinned.get("record_digest"):
        problems.append(f"{file_name}: the source set's own digest is not the one the package pinned")
    body = {key: value for key, value in stored.items() if key != "record_digest"}
    try:
        if stored.get("record_digest") != census._digest(body):
            problems.append(f"{file_name}: the source set's digest does not recompute")
    except (TypeError, ValueError):                                    # pragma: no cover - no ocurre hoy
        problems.append(f"{file_name}: the source set cannot be digested")
    return problems


def _shown(item: Mapping) -> dict:
    """El ítem **tal como se muestra**: el sellado más la sexta pregunta. El sellado no se modifica ni se reescribe."""
    return dict(item, extra_questions=list(EXTRA_QUESTIONS))


def load(path: Path | None = None) -> dict:
    """El paquete, verificado de punta a punta. ``{"ok", "problems", "digest", "items", "order", "groups", "limitations", "shown_variables", "cannot_conclude"}``. Nunca lanza."""
    result: dict = {"ok": False, "problems": [], "digest": None, "items": {}, "order": [], "groups": [],
                    "limitations": [], "shown_variables": list(FALLBACK_VARIABLES), "cannot_conclude": {}}
    loaded = index.load(path)
    if not loaded["ok"]:
        return {**result, "problems": list(loaded["problems"])}
    record = loaded["record"]
    problems: list = []
    sources = dict(record.get("package", {}).get("sources") or {})
    for file_name, pinned in sorted(sources.items()):
        problems.extend(_source_problems(file_name, pinned))
    if problems:
        return {**result, "problems": problems, "digest": loaded["digest"]}
    variables = None
    items: dict = {}
    for entry in record.get("trajectories") or ():
        file_name, scenario = entry["set_file"], entry["scenario_id"]
        stored = json.loads((census.REVISION / file_name).read_text(encoding="utf-8"))
        if variables is None and isinstance(stored.get("shown_variables"), list):
            variables = [dict(part) for part in stored["shown_variables"]]
        listed = stored.get("items")
        item = (listed or {}).get(scenario) if isinstance(listed, Mapping) else next(
            (part for part in (listed or ()) if isinstance(part, Mapping) and part.get("scenario_id") == scenario), None)
        if not isinstance(item, Mapping):
            problems.append(f"{entry['trajectory_id']}: the source set no longer holds this scenario")
            continue
        missing = [field for field in REQUIRED_FIELDS if field not in item]
        if missing:
            problems.append(f"{entry['trajectory_id']}: the stored scenario is missing " + ", ".join(missing))
            continue
        items[entry["trajectory_id"]] = {"trajectory_id": entry["trajectory_id"], "set_file": file_name,
                                        "stored": dict(item), "shown": _shown(item),
                                        "stored_item_digest": ftr.item_digest(item)}
    order = [identifier for identifier in (record.get("package", {}).get("order") or ()) if identifier in items]
    if len(order) != len(items):
        problems.append("the package's order does not name every trajectory it carries")
    groups = [dict(group) for group in (record.get("package", {}).get("groups") or ())]
    return {"ok": bool(items) and not problems, "problems": problems, "digest": loaded["digest"], "items": items,
            "order": order, "groups": groups, "limitations": [dict(part) for part in (record.get("limitations") or ())],
            "shown_variables": variables or list(FALLBACK_VARIABLES),
            "cannot_conclude": {entry["trajectory_id"]: list(entry.get("cannot_conclude") or ())
                                for entry in (record.get("trajectories") or ())},
            "candidate": record.get("package", {}).get("candidate"),
            "candidate_certification_at_lineage": record.get("package", {}).get("candidate_certification_at_lineage"),
            "record": record}


def sequence(order: Sequence) -> list:
    """Los escenarios ofrecidos, en el orden del paquete. Todos obligatorios: el paquete no trae ninguno opcional."""
    return [{"scenario_id": identifier, "required": True} for identifier in order]


def panels(item: Mapping, variables: Sequence) -> list:
    """Las variables que esta trayectoria puede dibujar, en el orden que el conjunto de origen declara."""
    series = dict(item.get("series") or {})
    return [dict(variable, points=[dict(point) for point in series[variable["key"]]])
            for variable in variables if variable["key"] in series]


def blind_view(entry: Mapping) -> dict:
    """TODO lo que la persona revisora ve de una trayectoria. No hay otra vista: ni categoría propuesta, ni auditoría, ni mecanismo."""
    item = entry["shown"]
    return {"trajectory_id": entry["trajectory_id"], "scenario_id": item["scenario_id"], "short": item["short"],
            "title": item["title"], "kind": item.get("kind"), "banner": item["banner"], "note": item["note"],
            "purpose": item["purpose"], "arrival": dict(item["arrival"]),
            "timeline": [dict(row) for row in item["timeline"]],
            "series": {key: [dict(point) for point in points] for key, points in dict(item["series"]).items()},
            "room": [dict(row) for row in item["room"]], "consciousness": [dict(row) for row in item["consciousness"]],
            "markers": [dict(marker) for marker in item["markers"]], "boundary": dict(item["boundary"]),
            "not_reached": [dict(row) if isinstance(row, Mapping) else {"step": str(row)} for row in item["not_reached"]],
            "same_course_as": item["same_course_as"],
            "questions": [dict(question, choices=list(question["choices"])) for question in ftr.required_questions(item)[0]]}


class PackageReviewLog(rr.ReReviewLog):
    """El estado durable de UNA persona revisora sobre UNA trayectoria del paquete: el mismo registro de eventos, en los archivos de esta revisión."""

    SUBDIR_NAME, RECORDS_NAME = SUBDIR, RECORDS_SUBDIR

    def __init__(self, root: Path, reviewer: str, entry: Mapping, *, set_digest: str, bundles: Any = None,
                 account: Mapping | None = None):
        self.entry = dict(entry)                                   # antes del padre: su `__init__` ya llama a `_stem()`
        super().__init__(root, reviewer, entry["shown"], set_digest=set_digest, bundles=bundles, account=account)

    def _stem(self) -> str:
        safe = str(self.entry["trajectory_id"]).replace("/", "_").replace(":", "-").replace(".json", "")
        return f"{safe}__{SET_ID}__{self.set_digest[:12]}__{self.item_digest}"

    def _record(self, state: Mapping) -> dict:
        body = {"record_type": RECORD_TYPE, "version": VERSION, "reviewer_ref": self.reviewer,
                "reviewer_role": self.account.get("role"), "set_id": SET_ID,
                "trajectory_id": self.entry["trajectory_id"], "scenario_id": self.item["scenario_id"],
                "linkage": {"package_digest": self.set_digest, "item_digest": self.item_digest,
                            "stored_item_digest": self.entry["stored_item_digest"], "set_file": self.entry["set_file"]},
                "first_pass": {"answers": dict(state["locked_answers"] or state["blind"]),
                               "comment": state["locked_comment"] if state["locked_comment"] is not None else state["blind_comment"],
                               "locked_at": state["locked_at"], "answers_at_lock": dict(state["locked_answers"] or state["blind"])},
                "overall": {"judgment": state["overall"], "comment": state["overall_comment"]},
                "comparator_shown": False, "event_log_head": state["head"], "statement": STATEMENT}
        body["record_id"] = ftr._digest(body)[:16]
        return body


def summarize(root: Path, reviewer: str, loaded: Mapping, *, bundles: Any = None) -> dict:
    """El resumen técnico de la sesión, derivado SÓLO de registros en disco que verifican contra el registro de eventos que los cerró. Tabula; no puntúa ni interpreta."""
    counts = {choice: 0 for choice in ftr.OVERALL}
    submitted, technical = [], []
    for identifier in loaded["order"]:
        entry = loaded["items"][identifier]
        log = PackageReviewLog(root, reviewer, entry, set_digest=loaded["digest"], bundles=bundles)
        state = log.state()
        record = ftr.read_record(log.record_path) if log.record_path.exists() else None
        if state["status"] == "UNREADABLE":
            technical.append(f"{identifier}: the saved answers cannot be read")
            continue
        if not state["submitted"]:
            if record is not None:
                technical.append(f"{identifier}: a record exists but the review was never closed (an interrupted submit)")
            continue
        if record is None:
            technical.append(f"{identifier}: the record of a submitted review is missing")
            continue
        body = {key: value for key, value in record.items() if key != "record_id"}
        if record.get("record_type") != RECORD_TYPE or record.get("record_id") != ftr._digest(body)[:16]:
            technical.append(f"{identifier}: the record does not recompute its identity")
            continue
        link = dict(record.get("linkage") or {})
        if (link.get("package_digest"), link.get("item_digest"), link.get("stored_item_digest")) != (
                loaded["digest"], log.item_digest, entry["stored_item_digest"]):
            technical.append(f"{identifier}: the record is linked to another package, item or trajectory")
            continue
        judgment = dict(record.get("overall") or {}).get("judgment")
        if judgment in counts:
            counts[judgment] += 1
        submitted.append({"trajectory_id": identifier, "scenario_id": record.get("scenario_id"),
                          "judgment": judgment, "record_id": record.get("record_id")})
    return {"record_type": SUMMARY_TYPE, "version": VERSION, "set_id": SET_ID, "reviewer_ref": reviewer,
            "package_digest": loaded["digest"], "candidate": loaded.get("candidate"),
            "overall_counts": counts, "scenarios": submitted, "technical_problems": technical,
            "reviewed": len(submitted), "of": len(loaded["order"]),
            "limitations": [dict(part) for part in loaded["limitations"]],
            "statement": STATEMENT,
            "not_in_this_summary": "NO_SCORE_NO_RANKING_NO_LEAGUE_TABLE_AND_NO_CLINICAL_VALIDATION"}


def write_summary(root: Path, summary: Mapping) -> dict:
    """El resumen, escrito donde esta revisión guarda los suyos. Reutiliza el escritor del entorno docente sin cambiarlo."""
    return ftr.write_summary(root, summary, subdir=SUBDIR)
