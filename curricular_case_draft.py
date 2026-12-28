"""The deterministic SKELETON of a case, assembled from a specification. It invents nothing.

WHY THIS EXISTS. ``curricular_program.propose`` says what a case would have to let a resident show.
``case_pipeline`` says what road that case must travel. Between the two there was a gap: nobody could see the
SHAPE of the thing a clinician is being asked to write, so "write a case for this competency" stayed an abstract
request. This module closes that gap by assembling the skeleton -- every field the catalogue's cases actually have,
with the ones the repository can already fill filled from its own data, and every other one marked as pending
clinical authoring, with the reason beside it.

WHAT IT IS NOT, and this is the whole point:

* it is NOT a case. Nothing here can be loaded by the simulator, and nothing pretends to be medicine;
* it is NOT the model-written draft. ``case_pipeline.DRAFTED`` means a draft written by the separate generation
  step that uses a language model; this is not that step and does not advance the pipeline to that state;
* it INVENTS NOTHING. Every filled field carries where it came from, and every field that would need a clinical
  judgement is empty on purpose and says so. A skeleton with a plausible-sounding history would be worse than no
  skeleton at all, because it would read as medicine nobody wrote.

WHAT IT REUSES. The fields of the catalogue's own cases (read from ``clinical_cases``, never typed here), the
observation vocabulary (``observation_opportunities``), and the specification the curricular program produced.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

SCHEMA = "case_skeleton_v1"
#: What a field that needs a clinician says, instead of saying something plausible.
PENDING = "PENDING_CLINICAL_AUTHORING"
#: What this skeleton is, said in every one it produces.
IS_NOT = ("not a case", "not the model-written draft", "not medicine", "not loadable by the simulator",
          "not a pipeline state: assembling a skeleton advances nothing")


class SkeletonError(ValueError):
    """A skeleton this module refuses to assemble. It fails closed; it never fills a field to get past."""


def catalogue_fields(family: str) -> tuple:
    """The fields the catalogue's own cases of this family have. Read, never typed here."""
    import clinical_cases
    variants = list((clinical_cases.FAMILIES.get(str(family)) or {}).get("variants") or ())
    if not variants:
        raise SkeletonError(f"{family!r} is not a family of the case catalogue")
    common: set = set(variants[0])
    for variant in variants[1:]:
        common &= set(variant)
    return tuple(sorted(common))


#: Which fields the repository can fill by itself, and from what. Everything else needs a clinician, by definition.
_FROM_THE_REPOSITORY = {
    "id": "the specification's own identifier, not a name a model chose",
    "engine": "the family the specification names, and the definitive actions that family already models",
    "observable": "the behaviors the competency requires, with the field of the record each one appears in",
}


def family_of(specification: Mapping) -> str:
    """The family the specification's clinical context names. Read from the specification, never assumed."""
    context = specification.get("clinical_context")
    family = str((context or {}).get("family") or "") if isinstance(context, Mapping) else ""
    if not family:
        raise SkeletonError("the specification does not name a clinical context with a family")
    return family


def _engine_block(specification: Mapping) -> dict:
    import clinical_cases
    family = family_of(specification)
    variants = list((clinical_cases.FAMILIES.get(family) or {}).get("variants") or ())
    modelled = sorted({action for variant in variants
                       for action in (dict(variant.get("engine") or {}).get("definitive_actions") or ())})
    return {"family": family, "definitive_actions_already_modelled": modelled,
            "variant_count_today": len(variants),
            "physiology": PENDING, "physiology_why": "which course this patient follows is a clinical decision"}


def _observable_block(specification: Mapping) -> list:
    rows = []
    for item in specification.get("behaviors_to_observe") or ():
        row = dict(item)
        rows.append({"code": row.get("behavior_id"), "behavior": row.get("behavior"),
                     "appears_in": list(row.get("records_in") or ()),
                     "observable_in_this_case": PENDING,
                     "observable_why": "whether this case in fact lets the behavior be shown is the curricular review"})
    return rows


def assemble(specification: Mapping, *, case_id: str) -> dict:
    """The skeleton of one case for one specification: filled where the repository knows, empty where it does not."""
    specification = dict(specification)
    if specification.get("schema") != "case_proposal_specification_v1":
        raise SkeletonError("a skeleton is assembled only from a case_proposal_specification_v1")
    if not str(case_id or "").strip():
        raise SkeletonError("a skeleton needs the identifier the specification is tracked by")
    family = family_of(specification)
    fields = catalogue_fields(family)
    skeleton: dict = {"schema": SCHEMA, "case_id": str(case_id), "assembled_from": {
        "competency": specification.get("competency"), "training_level": specification.get("training_level"),
        "family": family, "document": specification.get("document"),
        "clinical_context": specification.get("clinical_context")}}
    filled = {"id": str(case_id), "engine": _engine_block(specification),
              "observable": _observable_block(specification)}
    skeleton["fields"] = {}
    for name in fields:
        if name in filled:
            skeleton["fields"][name] = {"value": filled[name], "source": _FROM_THE_REPOSITORY[name]}
        else:
            skeleton["fields"][name] = {"value": PENDING,
                                        "source": "a clinician writes this: the repository has no value for it"}
    skeleton["must_declare"] = specification.get("the_case_must_declare")
    skeleton["behaviors_that_cannot_be_observed"] = list(
        specification.get("behaviors_that_cannot_be_observed_yet") or ())
    skeleton["pending_fields"] = sorted(name for name, item in skeleton["fields"].items()
                                        if item["value"] == PENDING)
    skeleton["filled_fields"] = sorted(name for name in skeleton["fields"] if name not in skeleton["pending_fields"])
    skeleton["is_not"] = list(IS_NOT)
    return skeleton


def specification_into_the_pipeline(specification: Mapping) -> dict:
    """The specification, entered into the road a case must travel. It enters at SPECIFIED and goes no further."""
    import case_pipeline
    if specification.get("schema") != "case_proposal_specification_v1":
        raise SkeletonError("only a case_proposal_specification_v1 enters the pipeline")
    import curricular_registry
    # 2026-12-28 (`TD-527`): esta puerta leia `document_state` en la RAIZ de la especificacion, y la especificacion lo
    # lleva DENTRO de su bloque `document` --que es la decision del 2026-12-22, para que un marco copiado no llegue sin
    # su estado--. La consecuencia, medida: NINGUNA especificacion podia entrar al camino, ni siquiera la de Urgencia,
    # con su documento verificado. Se lee donde el estado vive, y se mira primero el bloque y luego la raiz, para que
    # una especificacion que lo traiga suelto siga fallando cerrado en vez de pasar.
    documento = dict(specification.get("document") or {})
    state = str(documento.get("document_state") or specification.get("document_state") or "")
    if state != curricular_registry.VERIFIED:
        raise SkeletonError(
            f"a specification whose curricular document is {state or 'unstated'}, not {curricular_registry.VERIFIED}, "
            "does not enter the pipeline: the state travels inside the specification, and this is the door where it "
            "is checked")
    return case_pipeline.start(specification)
