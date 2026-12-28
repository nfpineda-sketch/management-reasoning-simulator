"""La vinculación completa: competencia → comportamiento observable → caso clínico → Management Trace.

QUÉ RESUELVE. Las piezas existían separadas: el marco declara competencias y comportamientos; el léxico liga cada
comportamiento a campos del registro; `clinical_cases.FAMILIES` tiene los contextos clínicos; y el Management Trace
tiene los campos. Lo que faltaba era la vinculación **de punta a punta**, en una sola lectura, para poder decir de
cada competencia dónde se observaría, en qué caso y con qué parte del registro.

QUÉ NO HACE. No decide que una familia sirve para una competencia: **eso es una decisión docente** y aquí sólo se
registra que el contexto existe y que el registro tiene el campo. No produce un juicio, no puntúa y una ausencia no
se lee como fracaso. Todo viaja con `PROPOSED_NOT_APPROVED`.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping, Sequence

import curricular_behaviors as cb
import curricular_capabilities as caps

MODULE_VERSION = "CURRICULAR_LINKAGE_V1"
APPROVAL = cb.PROPOSED
#: Qué campo del Management Trace sostiene cada camino del registro. El Trace es quien los produce.
TRACE_FIELDS = MappingProxyType({
    "reasoning.problem_representation": "clinical_trace: reasoning, con el origen que el encuentro registró",
    "priority": "clinical_trace: priority",
    "expected_by_resident": "clinical_trace: expected_by_resident, distinto de expected_by_model",
    "reassessment.resident": "clinical_trace: reassessment.resident",
    "reassessment.timing": "clinical_trace: reassessment.timing",
    "action.orders": "clinical_trace: action.orders y el libro de órdenes",
    "observed.changes": "clinical_trace: observed.changes (contexto, nunca conducta)",
    "observed.events": "clinical_trace: observed.events (contexto, nunca conducta)",
})
#: Las capacidades nuevas y el campo que cada una aporta al registro.
CAPABILITY_FIELDS = MappingProxyType({
    caps.HANDOVER: "curricular_capabilities.Handover: interpretation y observations, en campos distintos",
    caps.RECENT_CASES: "curricular_capabilities.RecentCaseContext: los casos que la persona vio antes",
})
#: **El cableado funcional, del 2026-12-20.** Antes, un comportamiento ligado por capacidad quedaba ligado y sin
#: camino: la capacidad existía como declaración y no llegaba al registro, así que no había dónde leer su evidencia.
#: Desde el cableado, `clinical_trace` conserva el contexto que el encuentro trajo y cada capacidad nombra los
#: caminos exactos donde esa evidencia vive (`curricular_capabilities.TRACE_PATHS`). Sigue siendo vinculación
#: **técnica**: que el camino exista y el registro lo lleve. Ni aprueba un marco ni valida nada educativamente.
CAPABILITY_TRACE_PATHS = MappingProxyType({name: tuple(paths) for name, paths in caps.TRACE_PATHS.items()})
WIRED_ON = caps.MODULE_VERSION and "2026-12-20"


class LinkageError(ValueError):
    """Una vinculación que no se puede construir como está declarada."""


def clinical_contexts() -> list:
    """Los contextos clínicos que el simulador modela hoy. Cuál sirve para qué es decisión docente."""
    import clinical_cases
    return sorted(clinical_cases.FAMILIES)


def _capability_for(behavior: str) -> str | None:
    said = str(behavior or "").lower()
    for capability, text in caps.OPENS.items():
        head = text.lower().split(" the ")[0]
        if head and head.rstrip(".") in said:
            return capability
    for capability, key in ((caps.HANDOVER, "handover"), (caps.RECENT_CASES, "recent-case")):
        if key in said:
            return capability
    return None


def link(program: Mapping) -> dict:
    """La vinculación de un programa entero, competencia por competencia y comportamiento por comportamiento."""
    program = dict(program or {})
    if not program.get("competencies"):
        raise LinkageError("a programme with no competencies cannot be linked")
    contexts = clinical_contexts()
    rows = []
    for competency in program["competencies"]:
        for binding in competency.get("bindings") or ():
            capability = _capability_for(binding["behavior"])
            # 2026-12-28 (`TD-531` resuelta): la evidencia que LIGA es la exigida por la clase de observación del
            # comportamiento, no toda ruta que el léxico casó. Un comportamiento que pretende observar razonamiento
            # no queda ligado por `priority` ni por `action.orders`: esos corroboran y van en su propio campo. Esta
            # capa leía `reads` entero y por eso contaba 31 ligados donde el programa contaba 23.
            evidence = list(binding.get("reads_required") if binding.get("observation_kinds")
                            else binding["reads"])
            corroborating = list(binding.get("reads_corroborating") or ())
            rows.append({
                "competency": competency["code"], "competency_label": competency["label"],
                "training_year": competency.get("training_year"),
                "behavior_id": binding["behavior_id"], "behavior": binding["behavior"],
                "locator": binding["locator"],
                # dónde está la evidencia en el registro, y de qué campo del Trace sale
                "record_fields": evidence,
                "corroborating_fields": corroborating,
                "observation_kinds": list(binding.get("observation_kinds") or ()),
                "missing_evidence_for": list(binding.get("missing_evidence_for") or ()),
                "context_fields": list(binding["context"]),
                "trace_fields": [TRACE_FIELDS[path] for path in evidence if path in TRACE_FIELDS],
                # qué capacidad hace falta, si hace falta alguna
                "needs_capability": capability,
                "capability_field": CAPABILITY_FIELDS.get(capability) if capability else None,
                # dónde vive esa evidencia en el registro, ahora que la capacidad está cableada. Una capacidad sin
                # caminos sería una capacidad declarada y no cableada: ligada, y sin nada que leer.
                "capability_trace_fields": list(CAPABILITY_TRACE_PATHS.get(capability) or ()) if capability else [],
                "reaches_the_record": bool(CAPABILITY_TRACE_PATHS.get(capability)) if capability else bool(evidence),
                # en qué contextos clínicos PODRÍA observarse: existencia, no idoneidad
                "clinical_contexts_available": contexts,
                "linked": bool(evidence) or capability is not None,
                "approval": APPROVAL,
            })
    linked = [row for row in rows if row["linked"]]
    by_capability = {name: [row["behavior_id"] for row in rows if row["needs_capability"] == name]
                     for name in caps.CAPABILITIES}
    return {
        "module_version": MODULE_VERSION, "program_id": program.get("program_id"),
        "behaviors": len(rows), "linked": len(linked), "unlinked": len(rows) - len(linked),
        "through_the_record": len([row for row in rows if row["record_fields"]]),
        "through_a_capability": len([row for row in rows if row["needs_capability"]]),
        # cuántos de los ligados tienen de verdad dónde leerse: el cableado es esto, medido
        "reaching_the_record": len([row for row in rows if row["reaches_the_record"]]),
        "linked_without_a_path": [row["behavior_id"] for row in rows if row["linked"] and not row["reaches_the_record"]],
        "by_capability": by_capability, "rows": rows,
        "what_this_is_not": ("that a clinical context exists does not mean it serves this competency: deciding "
                             "which family shows which behaviour is a faculty decision, recorded and never made "
                             "here. Nothing here is a judgement or a score"),
        "approval": APPROVAL,
    }


def end_to_end(program: Mapping, behavior_id: str) -> dict:
    """Un comportamiento, de punta a punta, para poder leer la cadena completa de una sola vez."""
    said = link(program)
    row = next((item for item in said["rows"] if item["behavior_id"] == behavior_id), None)
    if row is None:
        raise LinkageError(f"{behavior_id!r} is not a behavior of this programme")
    return {
        "1_document": dict(program.get("document") or {}).get("document"),
        "2_competency": f"{row['competency']} — {row['competency_label']}",
        "3_observable_behavior": row["behavior"],
        "4_where_in_the_document": row["locator"],
        "5_clinical_context": row["clinical_contexts_available"],
        "6_record_fields": row["record_fields"] or row["capability_trace_fields"] or None,
        "7_management_trace": (row["trace_fields"]
                              or [f"clinical_trace: {path}" for path in row["capability_trace_fields"]] or None),
        "8_capability_needed": row["needs_capability"],
        "9_capability_field": row["capability_field"],
        "10_reaches_the_record": row["reaches_the_record"],
        "linked": row["linked"], "approval": APPROVAL,
    }
