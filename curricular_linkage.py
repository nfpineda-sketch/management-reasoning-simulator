"""La vinculación completa: competencia → comportamiento observable → caso clínico → Management Trace.

QUÉ RESUELVE. Las piezas existían separadas: el marco declara competencias y comportamientos; el léxico liga cada
comportamiento a campos del registro; `clinical_cases.FAMILIES` tiene los contextos clínicos; y el Management Trace
tiene los campos. Lo que faltaba era la vinculación **de punta a punta**, en una sola lectura, para poder decir de
cada competencia dónde se observaría, en qué caso y con qué parte del registro.

QUÉ NO HACE. No decide que una familia sirve para una competencia: **eso es una decisión docente** y aquí sólo se
registra que el contexto existe y que el registro tiene el campo. No produce un juicio, no puntúa y una ausencia no
se lee como fracaso. Todo viaja con `PROPOSED_NOT_APPROVED`.

LA REGLA, DESDE EL 2026-12-31 (`TD-842` resuelta, `FD-EVIDENCE-01`). Lo que liga un comportamiento es la evidencia
que **exige la clase de observación** de su frase, y eso vale para **todas** las rutas de este módulo, incluida la
que pasa por una capacidad declarada. Una capacidad es el **sustrato** --el material que el encuentro trajo-- y no
evidencia de que la conducta ocurriera. Antes no era así, y por eso esta capa contaba un comportamiento más que
`curricular_registry` sobre los mismos 33: la medición completa, con el ANTES y el DESPUÉS comportamiento por
comportamiento, está en `test_curricular_evidence_class_analysis.py` y en
`docs/PHASE14_CURRICULAR_EVIDENCE_CLASS.md`.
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
#: caminos exactos donde ese MATERIAL vive (`curricular_capabilities.TRACE_PATHS`). Sigue siendo vinculación
#: **técnica**: que el camino exista y el registro lo lleve. Ni aprueba un marco ni valida nada educativamente.
#:
#: 2026-12-31 (`TD-842`): estos caminos son todos de `context.`, el prefijo que `curricular_behaviors` separa como
#: material del encuentro y nunca conducta de nadie. Por eso dejaron de decidir si un comportamiento alcanza el
#: registro: leerlos como evidencia de la conducta atribuía a la persona lo que hizo el simulador.
CAPABILITY_TRACE_PATHS = MappingProxyType({name: tuple(paths) for name, paths in caps.TRACE_PATHS.items()})
WIRED_ON = caps.MODULE_VERSION and "2026-12-20"


#: -- LA COMPUERTA ÚNICA DE LA CLASE DE EVIDENCIA (decisión docente del 2026-12-31, `TD-842` resuelta) ------------
#: «Resuelvo la contradicción a favor del criterio más riguroso. Toda ruta de vinculación curricular debe respetar
#: la clase de evidencia exigida por el comportamiento, incluidas las rutas que pasan por una capacidad declarada.
#: Registrar una reevaluación no demuestra automáticamente comprensión, adaptación o equifinalidad. Acepto que la
#: cobertura curricular disminuya cuando elimina inferencias injustificadas.»
DECISION = "FD-EVIDENCE-01 (2026-12-31)"

#: Las tres inferencias que la decisión nombra y que esta capa rechaza POR CÓDIGO, cada una con su control positivo
#: en `test_curricular_evidence_class.py`. Una inferencia rechazada **no** es un comportamiento fallido: es una
#: afirmación que el registro no sostiene, y el comportamiento queda en el estado que le corresponde.
INFERENCE_COMPREHENSION = "A_RECORDED_REASSESSMENT_DEMONSTRATES_COMPREHENSION"
INFERENCE_ADAPTATION = "A_RECORDED_REASSESSMENT_DEMONSTRATES_ADAPTATION"
INFERENCE_EQUIFINALITY = "A_RECORDED_REASSESSMENT_DEMONSTRATES_EQUIFINALITY"
FORBIDDEN_INFERENCES = (INFERENCE_COMPREHENSION, INFERENCE_ADAPTATION, INFERENCE_EQUIFINALITY)

#: Qué clase de observación sostiene cada una de las tres. La comprensión es el razonamiento causal y la adaptación
#: es su propia clase; la equifinalidad no es una clase de observación, sino una afirmación que se construye SOBRE
#: estados observados (`test_curricular_strategy_space_analysis.equifinality`), de modo que un comportamiento sin
#: evidencia exigible no puede entrar en ella. Por eso la tercera se rechaza siempre que se rechaza una de las dos.
INFERENCE_OF_THE_KIND = MappingProxyType({
    cb.CAUSAL_REASONING: INFERENCE_COMPREHENSION,
    cb.ADAPTATION: INFERENCE_ADAPTATION,
})

#: Por qué una capacidad declarada no liga nada. Sus caminos del registro son todos de `context.`
#: (`curricular_capabilities.TRACE_PATHS`), que es exactamente el prefijo que `curricular_behaviors` separa como
#: material del encuentro y nunca conducta de nadie. Leerlos como evidencia de la conducta atribuiría a la persona
#: lo que hizo el simulador. La capacidad es el SUSTRATO que vuelve observable el comportamiento: sin ella no hay
#: nada que comparar, y con ella sigue haciendo falta que la persona diga algo.
CAPABILITY_IS_SUBSTRATE = ("A declared capability is the material the encounter supplied, not evidence that the "
                           "resident's conduct occurred. Its record paths are all context paths, which this "
                           "repository separates from conduct before deciding anything.")


class LinkageError(ValueError):
    """Una vinculación que no se puede construir como está declarada."""


def _required_evidence(binding: Mapping) -> list:
    """La evidencia que EXIGE la clase de observación del comportamiento. Es la de `requirement_of`, sin segunda vía.

    Una sola definición, usada por todas las rutas de este módulo: ésa es toda la resolución de `TD-842`.
    """
    binding = dict(binding or {})
    if binding.get("observation_kinds"):
        return list(binding.get("reads_required") or ())
    return list(binding.get("reads") or ())


def refused_inferences(binding: Mapping) -> list:
    """Cuáles de las tres inferencias prohibidas produciría una ruta laxa sobre este comportamiento.

    Se deriva de `missing_evidence_for`, que es donde `curricular_behaviors.requirement_of` deja nombradas las
    clases que la frase pretende observar y para las que ningún campo exigible quedó ligado. Si una de ellas es el
    razonamiento causal o la adaptación, afirmarla con lo que el registro lleva --los campos de la reevaluación,
    o el material de una capacidad-- es exactamente la inferencia que la decisión prohíbe.
    """
    missing = list(dict(binding or {}).get("missing_evidence_for") or ())
    refused = [INFERENCE_OF_THE_KIND[kind] for kind in missing if kind in INFERENCE_OF_THE_KIND]
    if refused:
        # la equifinalidad se construye sobre estados observados: un comportamiento sin NINGUNA evidencia exigible
        # no puede sostenerla, y decirlo aquí es lo que impide que una lectura la dé por demostrada aguas abajo
        refused.append(INFERENCE_EQUIFINALITY)
    return refused


def unsupported_kind_claims(binding: Mapping) -> list:
    """Las clases que la frase pretende observar y que NINGÚN campo ligado sostiene, aunque el comportamiento sí
    esté ligado por otra de sus clases.

    Es la segunda mitad de la tercera afirmación, y es distinta de la primera: un comportamiento puede estar
    observado por su justificación causal y no tener dónde leerse su adaptación, porque la adaptación es una
    relación ENTRE pasos y ningún campo de un paso la lleva (`TD-280` a `TD-284`). Nombrarla **no** le quita la
    evidencia que sí tiene: le quita la afirmación que esa evidencia no sostiene. Por eso no lleva la
    equifinalidad, que aquí sí puede sostenerse por la clase que el comportamiento tiene observada.
    """
    uncovered = list(dict(binding or {}).get("uncovered_kinds") or ())
    return [INFERENCE_OF_THE_KIND[kind] for kind in uncovered if kind in INFERENCE_OF_THE_KIND]


def superseded_capability_for(behavior: str) -> str | None:
    """El emparejador ANTERIOR, conservado **sólo para medir** y usado por ninguna ruta.

    Tomaba la primera palabra de la frase de la capacidad y la buscaba como subcadena, de modo que «compares»
    bastaba para informar que un comportamiento necesita el contexto de casos recientes. Se conserva por la misma
    razón que el criterio laxo: el ANTES de la tabla es el criterio que de verdad estaba en pie, que eran los dos
    a la vez --emparejador laxo y regla laxa--, y medir uno con el otro ya arreglado daría un ANTES que nunca
    existió.
    """
    said = str(behavior or "").lower()
    for capability, text in caps.OPENS.items():
        head = text.lower().split(" the ")[0]
        if head and head.rstrip(".") in said:
            return capability
    for capability, key in ((caps.HANDOVER, "handover"), (caps.RECENT_CASES, "recent-case")):
        if key in said:
            return capability
    return None


def superseded_lax_linkage(binding: Mapping, capability: str | None) -> dict:
    """El criterio ANTERIOR, conservado **sólo para medir** y usado por ninguna ruta.

    Decía: ligado si hay cualquier campo exigible **o** si hay una capacidad declarada; y, habiendo capacidad,
    llega al registro si esa capacidad tiene caminos cableados, sin mirar la evidencia exigible. Se conserva
    porque un control positivo necesita el criterio que producía la inferencia: sin él, la comparación sería un
    relato. No lo lee ninguna pantalla, ningún módulo y ninguna otra función de este archivo.
    """
    evidence = _required_evidence(binding)
    paths = CAPABILITY_TRACE_PATHS.get(capability) if capability else None
    return {"rule": "SUPERSEDED_BY_" + DECISION, "adopted": False,
            "linked": bool(evidence) or capability is not None,
            "reaches_the_record": bool(paths) if capability else bool(evidence)}


def clinical_contexts() -> list:
    """Los contextos clínicos que el simulador modela hoy. Cuál sirve para qué es decisión docente."""
    import clinical_cases
    return sorted(clinical_cases.FAMILIES)


#: Qué capacidad aporta el MATERIAL de cada elemento del encuadre. El vínculo frase -> elemento no se escribe
#: aquí: lo da `encounter_framing.element_named_in`, con las palabras del propio currículo, que es el mismo
#: mecanismo que `curricular_behaviors.classify` usa para los huecos de encuadre. Una sola fuente, no dos.
#:
#: 2026-12-31 (`TD-842`, primera mitad). El emparejador anterior tomaba la PRIMERA PALABRA de la frase de la
#: capacidad --`OPENS[RECENT_CASES].split(" the ")[0]` es «compares»-- y la buscaba como subcadena, de modo que
#: **cualquier** comportamiento que dijera «compares» quedaba informado como necesitado de contexto de casos
#: recientes. Medido sobre Medicina de Urgencia: 5 comportamientos por capacidad, de los que **3** lo eran sólo
#: por esa palabra (`R3-01·b2`, `R1-03·b3`, `R1-04·b3`), cuyas frases no nombran el material de ninguna capacidad.
#: No es una regla más estricta: es que la anterior respondía por una coincidencia de verbo.
CAPABILITY_OF_THE_FRAMING_ELEMENT = MappingProxyType({
    "HANDOVER_IMPRESSION": caps.HANDOVER,
    "HANDOVER_AT_THE_DOOR": caps.HANDOVER,
    "RECENT_CASE_CONTEXT": caps.RECENT_CASES,
})


def _capability_for(behavior: str) -> str | None:
    """Qué capacidad del simulador aporta el material que esta frase nombra. None si no nombra ninguno.

    Se deriva del elemento del encuadre que la frase nombra, nunca del verbo con que empieza la frase de la
    capacidad: comparar no es comparar CON el contexto de casos recientes.
    """
    import encounter_framing
    element = encounter_framing.element_named_in(behavior)
    return CAPABILITY_OF_THE_FRAMING_ELEMENT.get(str(element)) if element else None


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
            # 2026-12-31 (`TD-842` resuelta, FD-EVIDENCE-01): una sola definición de la evidencia que liga, para
            # TODAS las rutas de este módulo, incluida la que pasa por una capacidad declarada.
            evidence = _required_evidence(binding)
            corroborating = list(binding.get("reads_corroborating") or ())
            refused = refused_inferences(binding)
            unsupported = unsupported_kind_claims(binding)
            lax = superseded_lax_linkage(binding, superseded_capability_for(binding["behavior"]))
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
                # dónde vive el MATERIAL de esa capacidad en el registro. Decirlo sigue sirviendo --sin material
                # no habría nada que comparar-- y desde FD-EVIDENCE-01 ya no decide nada: no liga ni hace que un
                # comportamiento alcance el registro.
                "capability_trace_fields": list(CAPABILITY_TRACE_PATHS.get(capability) or ()) if capability else [],
                # 2026-12-31 (FD-EVIDENCE-01): la capacidad es SUSTRATO y no evidencia, así que llegar al registro
                # es --para toda ruta-- tener evidencia de la clase que la frase pretende observar. Los caminos de
                # la capacidad siguen informándose arriba: dicen dónde está el material, no que nadie lo usara.
                "capability_is_substrate_not_evidence": CAPABILITY_IS_SUBSTRATE if capability else None,
                "reaches_the_record": bool(evidence),
                # en qué contextos clínicos PODRÍA observarse: existencia, no idoneidad
                "clinical_contexts_available": contexts,
                "linked": bool(evidence),
                # qué habría afirmado la ruta laxa sobre este comportamiento, y qué se rechaza. Una ausencia NO es
                # un fracaso: el estado que le corresponde lo da `curricular_behaviors.classify`, no esta capa.
                "refused_inferences": refused,
                "unsupported_kind_claims": unsupported,
                "capability_under_the_superseded_matcher": superseded_capability_for(binding["behavior"]),
                "linked_under_the_superseded_rule": lax["linked"],
                "reached_the_record_under_the_superseded_rule": lax["reaches_the_record"],
                "decision": DECISION,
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
        # 2026-12-31 (`TD-842` resuelta): lo que la resolución quita, dicho con números y no con una nota. Que la
        # cobertura baje es el resultado esperado de la decisión, no una regresión.
        "linked_under_the_superseded_rule": len([row for row in rows if row["linked_under_the_superseded_rule"]]),
        "reaching_the_record_under_the_superseded_rule":
            len([row for row in rows if row["reached_the_record_under_the_superseded_rule"]]),
        "behaviors_the_decision_unlinks": [row["behavior_id"] for row in rows
                                           if row["linked_under_the_superseded_rule"] and not row["linked"]],
        "through_a_capability_under_the_superseded_matcher":
            len([row for row in rows if row["capability_under_the_superseded_matcher"]]),
        "capabilities_the_superseded_matcher_invented": [
            row["behavior_id"] for row in rows
            if row["capability_under_the_superseded_matcher"] and not row["needs_capability"]],
        "refused_inferences": sorted({name for row in rows for name in row["refused_inferences"]}),
        "refused_inferences_by_behavior": {row["behavior_id"]: row["refused_inferences"]
                                           for row in rows if row["refused_inferences"]},
        "unsupported_kind_claims_by_behavior": {row["behavior_id"]: row["unsupported_kind_claims"]
                                                 for row in rows if row["unsupported_kind_claims"]},
        "forbidden_inferences_each_refused_somewhere": sorted(FORBIDDEN_INFERENCES) == sorted(
            {name for row in rows for name in row["refused_inferences"] + row["unsupported_kind_claims"]}),
        "decision": DECISION,
        "every_route_respects_the_evidence_class": all(
            row["linked"] == bool(row["record_fields"]) and row["reaches_the_record"] == bool(row["record_fields"])
            for row in rows),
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
