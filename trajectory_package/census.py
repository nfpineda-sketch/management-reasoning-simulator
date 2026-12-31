"""P10-TP · El CENSO de las trayectorias ya generadas y almacenadas en el árbol (sólo lectura, puro: sin Streamlit, sin motor, sin autoridad, sin núcleo común).

Primero medir, después construir. Este módulo no declara a mano ni un número: lee ``docs/revision/``, encuentra los conjuntos de
revisión sellados, y por cada uno MIDE:

* cuántas trayectorias (ítems) trae y con qué identificadores;
* si su digesto propio **recomputa** (es decir, si el registro es el almacenado);
* si declara **procedencia** según el contrato de versionado (``P3-388_HISTORICAL_RECORD_VERSIONING``);
* de qué **candidato** del núcleo salió, resuelto contra los registros del linaje (``PHASE2_AMENDMENT_*.json``) por digesto o
  por el nombre que el propio registro cita en sus fallos de sombra;
* si tiene **ruta de revisión**: qué módulo raíz carga ese archivo y si la página de ese módulo se le entrega al lanzador en
  ``app.py``. Medido sobre el texto de los módulos, no declarado en una tabla;
* si ya existe un **registro humano sellado** que nombre ese conjunto;
* qué **observables** trae cada trayectoria y cuáles **no se mueven nunca** en ella.

Ninguna de esas mediciones es una decisión: el censo dice lo que hay.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Mapping, Sequence

VERSION = "P10-TP-CENSUS"
ROOT = Path(__file__).resolve().parent.parent
REVISION = ROOT / "docs" / "revision"
CONTRACT = "P3-388_HISTORICAL_RECORD_VERSIONING"

#: Un conjunto de revisión es un registro con ``items`` y un ``record_type`` que lo nombra como conjunto de revisión. No se
#: listan a mano: se reconocen por su forma, para que un conjunto nuevo entre en el censo sin tocar este módulo.
_SET_TYPE = re.compile(r"REVIEW_SET$")
#: Un registro de revisión HUMANA: el veredicto que una persona docente ya dio sobre un conjunto.
_HUMAN_TYPE = re.compile(r"^HUMAN_FACULTY_.*REVIEW_RECORD$|^HUMAN_FACULTY_REVIEW_RECORD$")


def _digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")).hexdigest()


def _records() -> dict:
    """Cada JSON legible de ``docs/revision``, por nombre de archivo. Un archivo ilegible se informa, no revienta."""
    out: dict = {}
    for path in sorted(REVISION.glob("*.json")):
        try:
            out[path.name] = json.loads(path.read_text(encoding="utf-8"))
        except Exception as error:                                     # pragma: no cover - un registro ilegible no existe hoy
            out[path.name] = {"__unreadable__": f"{type(error).__name__}"}
    return out


def lineage() -> dict:
    """Los candidatos del núcleo, leídos del linaje: ``digesto -> {"amendment", "certification"}`` y ``nombre -> digesto``."""
    by_digest, by_name = {}, {}
    for name, record in _records().items():
        if not name.startswith("PHASE2_AMENDMENT_") or not isinstance(record, Mapping):
            continue
        amendment = record.get("amendment")
        amended = record.get("amended") if isinstance(record.get("amended"), Mapping) else {}
        certification = record.get("certification") if isinstance(record.get("certification"), Mapping) else {}
        core_digest = amended.get("core_digest")
        if not amendment or not core_digest:
            continue
        entry = {"amendment": amendment, "certification": certification.get("status"), "core_digest": core_digest,
                 "sources": amended.get("clinical_core_modules")}
        by_digest[core_digest] = entry
        by_name.setdefault(amendment, entry)
    return {"by_digest": by_digest, "by_name": by_name}


_CORE_NAME = re.compile(r"\bPHASE2_AMENDMENT_\d+\b")


def declared_candidate_of(record: Mapping) -> dict:
    """Lo que un registro SUCESOR declara sobre su propio candidato, en el bloque que el contrato del sucesor le pide.

    `TD-2401`. El contrato del registro sucesor pide seis campos, y el primero es «código y candidato»: un sucesor lo
    escribe en ``succession.generating_code_and_candidate`` con el **miembro** del linaje y su **digesto**. Esa es una
    declaración explícita del propio registro y es más fuerte que cualquier inferencia sobre su texto.

    Devuelve ``{}`` cuando el bloque no está o no nombra las dos cosas: esta vía no adivina nada.
    """
    succession = record.get("succession") if isinstance(record.get("succession"), Mapping) else {}
    block = succession.get("generating_code_and_candidate")
    if not isinstance(block, Mapping):
        return {}
    member, digest = block.get("core_member"), block.get("core_digest")
    if not isinstance(member, str) or not member or not isinstance(digest, str) or not digest:
        return {}
    return {"core_member": member, "core_digest": digest}


def candidate_of(record: Mapping, *, lineage_index: Mapping | None = None) -> dict:
    """De qué candidato del núcleo salió este registro, y **cómo se supo**.

    Cuatro vías, en orden, y la vía queda escrita junto al resultado: el digesto del núcleo en la procedencia; la
    declaración explícita del bloque de sucesión; el nombre que el propio registro cita en sus fallos de sombra; o nada, y
    entonces el candidato es ``None`` con su motivo. Adivinar no es una vía: un registro que no dice de qué candidato salió
    **no lo dice**, y eso es lo que el censo informa.

    `TD-2401`, la vía de la declaración. El motivo por el que existe está medido, no supuesto: de los tres registros
    sucesores sellados el 2026-12-31, dos traen ``clinical_core`` en su procedencia y la vía primaria los resuelve, pero
    ``PHASE4_OPIOID_REVIEW_SET_SUCCESSOR.json`` **no** lo trae, y como su bloque de diferencias medidas cita el candidato
    del antecesor junto al suyo, el escaneo de nombres encontraba DOS y el censo informaba ``SEVERAL_NAMED`` de un registro
    que dice su candidato con todas las letras. Leer la declaración no es una tolerancia: se exige además que el digesto
    declarado sea el que el linaje tiene para ese miembro, así que una declaración que no cuadre queda con su problema
    escrito y **no** se convierte en un candidato.
    """
    index = lineage_index or lineage()
    provenance = record.get("provenance") if isinstance(record.get("provenance"), Mapping) else {}
    generating = provenance.get("generating_code") if isinstance(provenance.get("generating_code"), Mapping) else {}
    core_digest = generating.get("clinical_core")
    if core_digest:
        entry = index["by_digest"].get(core_digest)
        return {"candidate": (entry or {}).get("amendment"), "core_digest": core_digest, "how": "PROVENANCE_CORE_DIGEST",
                "certification_at_lineage": (entry or {}).get("certification"),
                "problem": None if entry else "the provenance names a core digest that the lineage does not hold"}
    declared = declared_candidate_of(record)
    if declared:
        member, digest = declared["core_member"], declared["core_digest"]
        entry = index["by_digest"].get(digest)
        agrees = bool(entry) and entry.get("amendment") == member
        return {"candidate": member if agrees else None, "core_digest": digest, "how": "DECLARED_BY_THE_SUCCESSION_BLOCK",
                "certification_at_lineage": (entry or {}).get("certification") if agrees else None,
                "problem": None if agrees else
                (f"the succession block declares {member} with a core digest the lineage does not hold" if not entry else
                 f"the succession block declares {member} with the core digest of {entry.get('amendment')}")}
    text = json.dumps(record, sort_keys=True, default=str)
    named = sorted(set(_CORE_NAME.findall(text)))
    if len(named) == 1:
        entry = index["by_name"].get(named[0]) or {}
        return {"candidate": named[0], "core_digest": entry.get("core_digest"), "how": "NAMED_IN_THE_RECORD",
                "certification_at_lineage": entry.get("certification"), "problem": None}
    if len(named) > 1:
        return {"candidate": None, "core_digest": None, "how": "SEVERAL_NAMED", "certification_at_lineage": None,
                "problem": f"the record names more than one core candidate: {', '.join(named)}"}
    return {"candidate": None, "core_digest": None, "how": "NOT_DECLARED", "certification_at_lineage": None,
            "problem": "the record does not declare which core candidate produced it"}


#: Las palabras con las que un registro dice que corrió con la vista previa de certificación pedida, o que la compuerta del
#: linaje rechazó el núcleo activo. Las dos cosas limitan lo que una revisión podría concluir, y por eso se miden.
_PREVIEW_KEYS = ("core_certification_preview_requested", "the_lineage_gate_refused_the_active_core")


def preview_of(record: Mapping) -> dict:
    """Bajo qué condición de la compuerta del linaje corrió este registro, si lo dice."""
    under = record.get("generated_under") if isinstance(record.get("generated_under"), Mapping) else {}
    summary = record.get("summary") if isinstance(record.get("summary"), Mapping) else {}
    failures = summary.get("shadow_failures") if isinstance(summary.get("shadow_failures"), list) else []
    declared = {key: under.get(key) for key in _PREVIEW_KEYS if key in under}
    not_certified = [str(entry) for entry in failures if "NotCertified" in str(entry) or "not a certified member" in str(entry)]
    return {"declared": declared or None, "lineage_refusals": not_certified,
            "ran_against_a_noncertified_core": bool(not_certified) or bool(under.get("the_lineage_gate_refused_the_active_core"))}


def _items_of(record: Mapping) -> dict:
    """Los ítems del conjunto, por identificador de escenario. Acepta las dos formas que el árbol ya usa: lista y diccionario."""
    listed = record.get("items")
    if isinstance(listed, Mapping):
        return {str(key): value for key, value in listed.items() if isinstance(value, Mapping)}
    if isinstance(listed, list):
        out = {}
        for position, item in enumerate(listed):
            if not isinstance(item, Mapping):
                continue
            identifier = str(item.get("scenario_id") or position)
            # Un conjunto con el mismo escenario repetido (tres testigos del mismo FR-B) se distingue por su posición:
            # son trayectorias distintas, no una sobrescribiendo a la otra.
            key = identifier if identifier not in out else f"{identifier}#{position}"
            out[key] = item
        return out
    return {}


_OBSERVABLE_WORDS = ("sbp", "dbp", "map", "hr", "pulse", "respiratory_rate", "rr", "spo2", "crt_s", "crt", "lactate", "hb",
                     "haemoglobin", "hemoglobin")


def observables_of(item: Mapping) -> dict:
    """Qué observables trae esta trayectoria, cuáles **no se mueven** en toda ella, y de dónde sale cada valor que se muestra.

    «No se mueve» es literal: todos sus valores son el mismo número. Revisar un observable que nunca se mueve no informa nada
    de su mecanismo, y eso es parte de lo que una revisión de este paquete NO podría concluir.
    """
    series = item.get("series") if isinstance(item.get("series"), Mapping) else {}
    moved, still, empty = [], [], []
    for key, points in sorted(series.items()):
        values = [point.get("value") for point in points if isinstance(point, Mapping)] if isinstance(points, list) else []
        values = [value for value in values if value is not None]
        if not values:
            empty.append(key)
        elif len(set(values)) == 1:
            still.append(key)
        else:
            moved.append(key)
    room = item.get("room") if isinstance(item.get("room"), list) else []
    from_core, from_legacy = set(), set()
    for point in room:
        if not isinstance(point, Mapping):
            continue
        core = point.get("core") if isinstance(point.get("core"), Mapping) else {}
        legacy = point.get("room") if isinstance(point.get("room"), Mapping) else {}
        from_core |= {key for key in core if key in _OBSERVABLE_WORDS}
        from_legacy |= {key for key in legacy if key in _OBSERVABLE_WORDS}
    consciousness = item.get("consciousness") if isinstance(item.get("consciousness"), list) else []
    readings = sorted({key for point in consciousness if isinstance(point, Mapping) for key in point if key != "minute"})
    return {"series": sorted(series), "moved": moved, "never_moves": still, "empty": empty,
            "shown_from_the_common_core": sorted(from_core), "shown_from_the_legacy_engine": sorted(from_legacy),
            "consciousness_readings": readings,
            "not_reached": [str(step) for step in (item.get("not_reached") or [])],
            "same_course_as": item.get("same_course_as")}


def _root_modules() -> dict:
    """El texto de cada módulo raíz que no es un arnés. Con él se mide quién carga qué, en vez de declararlo."""
    return {path.name: path.read_text(encoding="utf-8", errors="replace")
            for path in sorted(ROOT.glob("*.py")) if not path.name.startswith("test_")}


def route_of(file_name: str, *, modules: Mapping | None = None, app: str | None = None) -> dict:
    """La ruta de revisión de un conjunto, MEDIDA: qué módulo lo carga y si su página llega a la aplicación.

    Un conjunto que ningún módulo carga no tiene ruta. Un conjunto que un módulo carga pero cuya página la aplicación no
    importa tampoco la tiene: nadie puede abrirlo.
    """
    modules = modules if modules is not None else _root_modules()
    app_text = app if app is not None else (ROOT / "app.py").read_text(encoding="utf-8", errors="replace")
    loaders = sorted(name for name, text in modules.items() if file_name in text and name != "app.py")
    # El cargador es el módulo que fija el archivo como SU conjunto (``SET_PATH``), no el que sólo lo nombra en un comentario.
    owners = sorted(name for name in loaders
                    if re.search(r"^SET_PATH\s*=.*" + re.escape(file_name.replace(".json", "")), modules[name], re.M))
    pages = sorted(name for name in owners if f"import {name[:-3]}_ui" in app_text)
    return {"loaded_by": loaders, "owned_by": owners, "page_in_app": pages, "has_a_route": bool(pages)}


_JSON_NAME = re.compile(r"\b[A-Za-z0-9_]+\.json\b")


def human_reviews() -> list:
    """Los registros humanos sellados, cada uno con lo que **nombra** y lo que reporta. Vincularlos a un conjunto es otra cosa (``_links_to``)."""
    out = []
    for name, record in _records().items():
        if not isinstance(record, Mapping) or not _HUMAN_TYPE.match(str(record.get("record_type") or "")):
            continue
        review = record.get("review") if isinstance(record.get("review"), Mapping) else record
        scenarios = review.get("scenarios") if isinstance(review.get("scenarios"), (list, Mapping)) else record.get("scenarios")
        text = json.dumps(record, default=str)
        out.append({"record": name,
                    "overall_counts": review.get("overall_counts") or record.get("overall_counts"),
                    "scenarios": sorted(scenarios) if isinstance(scenarios, Mapping) else
                                 [str((item or {}).get("scenario_id") or item) for item in (scenarios or [])],
                    "not_verified": record.get("not_verified") or review.get("not_verified"),
                    "names_files": sorted(set(_JSON_NAME.findall(text))),
                    "names_text": text})
    return sorted(out, key=lambda entry: entry["record"])


def _links_to(human: Mapping, *, file_name: str, set_id: Any, scenarios: Sequence) -> bool:
    """¿Este registro humano es el veredicto de ESTE conjunto? Dos condiciones, las dos exigidas.

    (a) nombra el archivo del conjunto, exactamente, o su ``set_id`` exacto; y (b) los escenarios que reporta son un
    subconjunto no vacío de los del conjunto. Una sola de las dos vincularía de más: los identificadores ``FR-B``…``FR-G``
    viven en tres conjuntos distintos, y un registro humano cita los registros humanos anteriores sin ser su veredicto.
    """
    named = file_name in human["names_files"]
    if not named and set_id:
        named = re.search(r"\b" + re.escape(str(set_id)) + r"\b", human["names_text"]) is not None
    reported = [entry for entry in human["scenarios"] if entry]
    return bool(named and reported and set(reported) <= {str(entry).split("#")[0] for entry in scenarios})


def sets() -> list:
    """El censo, conjunto por conjunto. Cada entrada es medida; ninguna está escrita a mano."""
    index, modules = lineage(), _root_modules()
    app_text = (ROOT / "app.py").read_text(encoding="utf-8", errors="replace")
    humans = human_reviews()
    out = []
    for name, record in _records().items():
        if not isinstance(record, Mapping) or not _SET_TYPE.search(str(record.get("record_type") or "")):
            continue
        items = _items_of(record)
        if not items:
            continue
        body = {key: value for key, value in record.items() if key != "record_digest"}
        try:
            recomputes = record.get("record_digest") == _digest(body)
        except (TypeError, ValueError):                                # pragma: no cover - no ocurre hoy
            recomputes = False
        provenance = record.get("provenance") if isinstance(record.get("provenance"), Mapping) else {}
        set_id = record.get("set_id") or (provenance.get("record_id") if provenance else None)
        human = [{key: value for key, value in entry.items() if key != "names_text"} for entry in humans
                 if _links_to(entry, file_name=name, set_id=set_id, scenarios=sorted(items))]
        limitations = record.get("limitations") if isinstance(record.get("limitations"), list) else []
        out.append({
            "file": name, "record_type": record.get("record_type"), "set_id": set_id, "version": record.get("version"),
            "state": record.get("state"), "decision_reference": record.get("decision_reference"),
            "record_digest": record.get("record_digest"), "digest_recomputes": recomputes,
            "trajectories": len(items), "scenarios": sorted(items),
            "provenance_declared": bool(provenance) and provenance.get("contract") == CONTRACT,
            "provenance": provenance or None,
            "supersedes": (provenance.get("supersedes") if provenance else None),
            "candidate": candidate_of(record, lineage_index=index),
            "preview": preview_of(record),
            "route": route_of(name, modules=modules, app=app_text),
            "human_review": human,
            "limitations": [entry.get("id") if isinstance(entry, Mapping) else str(entry) for entry in limitations],
            "observables": {identifier: observables_of(item) for identifier, item in items.items()},
        })
    return sorted(out, key=lambda entry: entry["file"])


def superseded_files(census: list | None = None) -> set:
    """Los archivos que un sucesor nombra como superados. Sus trayectorias siguen ahí, byte por byte, y **no se vuelven a contar**."""
    out = set()
    for entry in census if census is not None else sets():
        supersedes = entry.get("supersedes")
        if isinstance(supersedes, Mapping) and supersedes.get("record"):
            out.add(str(supersedes["record"]))
    return out


def summary(census: list | None = None) -> dict:
    """Las cifras del censo, de una vez: el único sitio donde este paquete dice un número sobre sí mismo."""
    census = census if census is not None else sets()
    superseded = superseded_files(census)
    live = [entry for entry in census if entry["file"] not in superseded]
    return {
        "files": len(census), "superseded_files": sorted(superseded), "live_files": len(live),
        "trajectories_in_every_representation": sum(entry["trajectories"] for entry in census),
        "trajectories_live": sum(entry["trajectories"] for entry in live),
        "with_a_route": sum(entry["trajectories"] for entry in live if entry["route"]["has_a_route"]),
        "without_a_route": sum(entry["trajectories"] for entry in live if not entry["route"]["has_a_route"]),
        "with_provenance": sum(entry["trajectories"] for entry in live if entry["provenance_declared"]),
        "without_provenance": sum(entry["trajectories"] for entry in live if not entry["provenance_declared"]),
        "with_a_human_verdict": sum(entry["trajectories"] for entry in live if entry["human_review"]),
        "without_a_human_verdict": sum(entry["trajectories"] for entry in live if not entry["human_review"]),
        "candidates": sorted({str(entry["candidate"]["candidate"]) for entry in live}),
        "digests_that_do_not_recompute": [entry["file"] for entry in census if not entry["digest_recomputes"]],
    }
