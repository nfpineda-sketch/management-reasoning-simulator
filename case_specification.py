"""What it means for a case specification to be COMPLETE, and exactly what is still missing to write a case.

WHERE THIS SITS. ``curricular_program.propose`` builds a specification from one competency, one training level and
one clinical context. ``case_pipeline`` holds the states a case travels afterwards. Between the two there was no
answer to a plain question: **is this specification finished?** The pipeline only checked that it had a schema and
at least one observable behavior, so a hand-made dict with those two keys could enter it and travel to the end.

WHAT THIS MODULE ADDS, and nothing more:

    completeness(spec)          which fields a specification must carry, which later step consumes each one,
                                what is missing, and which state it reaches -- never more than SPECIFIED.
    digest(spec)                the specification's own fingerprint, over its canonical bytes. Deterministic:
                                the same competency, level and context give the same digest, always.
    executable_case_gap(spec)   what is STILL missing to write a case that this simulator can run, measured by
                                reading the real constructor's signature -- field by field, with the module each
                                one belongs to, never in the abstract.
    catalogue_satisfaction(..)  whether any case that ALREADY EXISTS in that clinical context could satisfy the
                                specification, and, when none can, why -- measured, not assumed.
    bridge(program, ...)        the whole deterministic road from a competency and a level to a specification,
                                its completeness, its digest and both measurements, in one call and with no model.

WHAT IT NEVER DOES.

* It does not generate, draft, review, validate or approve a case. Writing a case is the separate step that uses a
  language model and is not authorized; this measures the distance to it and stops.
* It does not open any door to residents. ``usable_with_residents`` is false in every state of the pipeline, and a
  complete specification is still only a specification: ``COMPLETE_SPECIFICATION_NOT_A_CASE`` says so in its name.
* It does not score, rank or judge. A missing field is a missing field, never a deficiency of anyone.
* It writes no curriculum, declares no opportunity and invents no clinical field: every field name it reports is
  read at run time from the module that owns it.

NO MODEL, NO RANDOMNESS, NO CLOCK. Everything here is a pure function of the declared programme, the curriculum
this repository already verified and the case bank. A test compares two runs byte for byte.
"""
from __future__ import annotations

import hashlib
import inspect
import json
from typing import Any, Mapping

#: The schema of what this module returns, so a stored report says which code wrote it.
SCHEMA = "case_specification_completeness_v1"

#: Carried by every report this module builds, because none of them approves anything. Taken from where it is
#: declared (``curricular_sources``) and not restated.
NOT_APPROVED_FOR_ASSESSMENT = "NOT_APPROVED_FOR_ASSESSMENT"

#: The two states a SPECIFICATION can be in. Neither is a case and neither reaches a resident.
INCOMPLETE = "INCOMPLETE_SPECIFICATION"
COMPLETE = "COMPLETE_SPECIFICATION_NOT_A_CASE"
STATES = (INCOMPLETE, COMPLETE)

STATE_MEANING = {
    INCOMPLETE: ("Something a later step needs is not in it. The pipeline refuses to start from it, because a "
                 "review that cannot see what it is reviewing is not a review."),
    COMPLETE: ("Everything the later steps need is in it. It is still a specification: no narrative, no findings, "
               "no physiology, and nobody may use it with a resident."),
}

#: What a specification must carry, and WHICH LATER STEP consumes it. The second column is the justification: a
#: field is required here because a step of ``case_pipeline`` or one of the two validations reads it, not because
#: this module would like to have it.
REQUIRED_FIELDS: tuple = (
    ("competency",
     "which competency, with where it is in the official document",
     "the curricular review, which answers whether the case lets THIS competency be shown"),
    ("document",
     "the official document behind the competency, with its verification",
     "the curricular review, which cannot confirm a competency whose document nobody verified"),
    ("document.document_state",
     "whether that document was VERIFIED against the official text, machine readable and not as prose",
     "this module, which refuses to let an unverified curriculum start a pipeline at all"),
    ("training_level",
     "the training level the case is for",
     "the curricular review: the same behavior is read differently at different levels"),
    ("clinical_context",
     "the clinical family the case belongs to",
     "the clinical validation, which validates the medicine of that family"),
    ("behaviors_to_observe",
     "the observable behaviors the encounter must let a resident show, each with the record field it lands in",
     "case_pipeline.advance(CURRICULAR_REVIEWED), which confirms EXACTLY these and no others"),
    ("behaviors_that_cannot_be_observed_yet",
     "the behaviors of this competency that no field of the record can carry, with their declared reason",
     "the curricular review, so that a gap cannot be confirmed as observable"),
    ("observation_opportunity",
     "by which rule an encounter can have this opportunity, and what each existing case declares today",
     "the curricular review, which checks that the case declares its own opportunity"),
    ("the_case_must_declare",
     "the three fields this repository requires of an opportunity declaration",
     "case_pipeline.advance(CURRICULAR_REVIEWED), which refuses a declaration missing any of them"),
)

#: A field that must be there AND must not be empty. ``behaviors_that_cannot_be_observed_yet`` is deliberately not
#: here: a competency with no gap legitimately has an empty list, and demanding a gap would be absurd.
MUST_NOT_BE_EMPTY = ("competency", "document", "clinical_context", "behaviors_to_observe",
                     "observation_opportunity", "the_case_must_declare")

#: How a required field of the executable case relates to the specification. Three different things, not degrees.
SUPPLIED = "SUPPLIED_BY_THE_SPECIFICATION"
CONSTRAINED = "CONSTRAINED_BY_THE_SPECIFICATION_BUT_NOT_SUPPLIED"
NEEDS_AUTHORSHIP = "NEEDS_CLINICAL_AUTHORSHIP_THE_SPECIFICATION_CANNOT_DERIVE"
GAP_CLASSES = (SUPPLIED, CONSTRAINED, NEEDS_AUTHORSHIP)

GAP_CLASS_MEANING = {
    SUPPLIED: "The specification already carries this value; the generation step would copy it, not invent it.",
    CONSTRAINED: ("The specification narrows what this may be -- it names the vocabulary or the set it must come "
                  "from -- and does not say which value. Choosing inside that set is still authorship."),
    NEEDS_AUTHORSHIP: ("Nothing deterministic produces it. It is clinical content: a person writes it, or the "
                       "separate generation step proposes it and a clinician validates it."),
}

#: Where each required argument of the executable constructor would come from, named by module and field. Written
#: once, here, because it is the ANSWER this module exists to give; the argument names themselves are read from
#: the constructor at run time and never copied.
_WHERE_IT_COMES_FROM: dict = {
    "identifier": (CONSTRAINED, "clinical_cases.FAMILIES[<family>]['variants'][*]['id']",
                   "a new id in the family's own naming, which the specification constrains and does not choose"),
    "family": (SUPPLIED, "clinical_cases.FAMILIES",
               "the specification's clinical_context['family'], which is one of the twelve this engine models"),
    "age": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['patient']['age_years']", "a clinical choice"),
    "sex": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['patient']['sex']", "a clinical choice"),
    "comorbidities": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['patient']['comorbidities']",
                      "a clinical choice that the physiology then has to honour"),
    "presentation": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['presentation']",
                     "the prose the resident reads; no deterministic source exists for it"),
    "history": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['history']",
                "what each question answers, including what the case withholds until asked"),
    "examination": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['examination']", "the findings of each system"),
    "observable": (NEEDS_AUTHORSHIP, "clinical_cases._observable(...) -> <case>['observable']",
                   "the arrival vitals, which the engine's baselines are then read from"),
    "investigations": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['investigations']",
                       "every study's result and duration; the engine reads its baselines from three of them"),
    "diagnosis": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['faculty']['diagnosis']", "a clinical choice"),
    "findings": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['faculty']['discriminating_findings']",
                 "what distinguishes this case from its neighbours in the family"),
    "focus": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['faculty']['management_focus']", "a clinical choice"),
    "questions": (NEEDS_AUTHORSHIP, "clinical_cases.<case>['faculty']['review_questions']",
                  "the faculty's own review questions"),
    "actions": (CONSTRAINED, "clinical_cases.<case>['engine']['definitive_actions']",
                "the specification names what the family already models (definitive_actions_modelled); which of "
                "them this case accepts is still a clinical choice"),
}


class SpecificationError(ValueError):
    """A specification that cannot be measured as this module requires."""


def _canonical(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def digest(specification: Mapping) -> dict:
    """The specification's own fingerprint, over its canonical bytes. Two equal specifications digest equally."""
    specification = dict(specification or {})
    if specification.get("schema") != "case_proposal_specification_v1":
        raise SpecificationError("a digest is taken over a case proposal specification")
    body = _canonical(specification)
    return {"algorithm": "sha256", "digest": hashlib.sha256(body.encode("utf-8")).hexdigest(),
            "bytes": len(body.encode("utf-8")),
            "over": sorted(specification),
            "what_it_is_not": ("The fingerprint of a specification, not of a case. It changes if any input of the "
                               "specification changes, and it proves nothing about clinical correctness.")}


def completeness(specification: Mapping) -> dict:
    """Is this specification finished? Which fields, which step consumes each, what is missing, which state.

    The answer never exceeds ``case_pipeline.SPECIFIED``: a complete specification is the FIRST state of the
    pipeline and not one step further, and no state of that pipeline is usable with a resident.
    """
    import case_pipeline as pipe
    import observation_opportunities
    specification = dict(specification or {})
    if specification.get("schema") != "case_proposal_specification_v1":
        raise SpecificationError("completeness is measured on a case proposal specification")
    missing, present = [], []
    for name, what, consumed_by in REQUIRED_FIELDS:
        if "." in name:                 # a nested requirement, measured below with the reason it exists
            continue
        value = specification.get(name)
        absent = name not in specification or (name in MUST_NOT_BE_EMPTY and not value)
        (missing if absent else present).append(
            {"field": name, "what_it_is": what, "consumed_by": consumed_by,
             **({"why_missing": ("the specification does not carry it" if name not in specification
                                 else "the specification carries it and it is empty")} if absent else {})})
    # THE DOCUMENT'S VERIFICATION, enforced where this repository had already written down the reason for it
    # (the ``document`` row above: "the curricular review ... cannot confirm a competency whose document nobody
    # verified"). Until 2026-12-21 the row required only that the field be non-empty, and the provisional
    # programme of the adaptability test satisfied it with "not verified" and "nobody": measured, it reached
    # COMPLETE and started a pipeline. Fail closed -- a specification that does not AFFIRM the verification is
    # incomplete, whichever of the two reasons applies.
    import curricular_program as cp
    document = dict(specification.get("document") or {})
    document_state = str(document.get("document_state") or "")
    if not cp.may_read_evidence(document_state):
        missing.append({
            "field": "document.document_state",
            "what_it_is": cp.VERIFIED,
            "consumed_by": "case_specification.completeness, before any step of case_pipeline",
            "why_missing": (f"the document is {document_state or cp.NOT_VERIFIED}: a case may not be specified "
                            f"from a curriculum nobody verified against its official text"
                            if document_state != cp.PROVISIONAL else
                            "the programme is a provisional sample, not an official curriculum: its competencies "
                            "are not criteria and a case may not be built from them"),
        })
    else:
        present.append({"field": "document.document_state", "what_it_is": cp.VERIFIED,
                        "consumed_by": "case_specification.completeness, before any step of case_pipeline"})
    # The opportunity declaration vocabulary must be the repository's own, not a rewrite of it.
    declared = dict(specification.get("the_case_must_declare") or {})
    wanted = list(observation_opportunities._NEEDS["yes"])
    if declared and list(declared.get("when_yes") or ()) != wanted:
        missing.append({"field": "the_case_must_declare.when_yes", "what_it_is": ", ".join(wanted),
                        "consumed_by": "case_pipeline.advance(CURRICULAR_REVIEWED)",
                        "why_missing": "it does not match observation_opportunities, so a review could not pass"})
    state = COMPLETE if not missing else INCOMPLETE
    return {
        "schema": SCHEMA, "state": state, "meaning": STATE_MEANING[state],
        "required": [{"field": name, "what_it_is": what, "consumed_by": consumed_by}
                     for name, what, consumed_by in REQUIRED_FIELDS],
        "document_verification": {"document_state": document_state or cp.NOT_VERIFIED,
                                  "may_specify_a_case_from_it": cp.may_read_evidence(document_state),
                                  "why": ("Only a document verified against its official text may be the source "
                                          "of a case specification. The other states are two different reasons "
                                          "not to, and neither is a degree of the first.")},
        "present": present, "missing": missing,
        # the two validations, read from where they are defined and never restated here
        "curricular_validation": {"step": pipe.CURRICULAR_REVIEWED,
                                  "needs_recorded": list(pipe.requirements_for(pipe.CURRICULAR_REVIEWED)),
                                  "opportunity_fields": wanted,
                                  "answers": pipe.STATE_MEANING[pipe.CURRICULAR_REVIEWED]},
        "clinical_validation": {"step": pipe.CLINICALLY_VALIDATED,
                                "needs_recorded": list(pipe.requirements_for(pipe.CLINICALLY_VALIDATED)),
                                "answers": pipe.STATE_MEANING[pipe.CLINICALLY_VALIDATED]},
        "reaches_state": pipe.SPECIFIED if state == COMPLETE else None,
        "usable_with_residents": False,
        "what_this_is_not": ("Completeness of a SPECIFICATION. A complete specification is not a case, is not "
                             "clinically validated and reaches no resident: the pipeline's own final state only "
                             "means development use, and the pilot decision is postponed."),
    }


def executable_case_requirements() -> dict:
    """What an executable case of this simulator requires, read from the real constructor and not from a copy.

    ``clinical_cases._case`` is what every case in the bank is built by, so its signature IS the contract. Reading
    it at run time means this report cannot drift from the code: a new required argument appears here by itself.
    """
    import clinical_cases
    signature = inspect.signature(clinical_cases._case)
    required, optional = [], []
    for name, parameter in signature.parameters.items():
        if parameter.kind in (parameter.VAR_POSITIONAL, parameter.VAR_KEYWORD):
            continue
        (optional if parameter.default is not inspect.Parameter.empty else required).append(name)
    return {"constructor": "clinical_cases._case", "required": required, "optional": optional,
            "optional_meaning": ("Family-specific physiology the engine reads when it is given: a case of a family "
                                 "that does not model one simply does not pass it."),
            "families_modelled": sorted(clinical_cases.FAMILIES),
            "what_this_is_not": ("The contract of an executable case, read from the constructor itself. It says "
                                 "nothing about whether a case built this way is clinically correct.")}


def executable_case_gap(specification: Mapping) -> dict:
    """What is STILL missing to write a case this simulator can run -- field by field, with its module.

    Measured, not asserted: the required arguments come from the constructor's signature, and each one is placed
    in one of three classes, with where its value would live.
    """
    specification = dict(specification or {})
    if specification.get("schema") != "case_proposal_specification_v1":
        raise SpecificationError("the gap to an executable case is measured on a case proposal specification")
    contract = executable_case_requirements()
    family = dict(specification.get("clinical_context") or {}).get("family")
    fields = []
    for name in contract["required"]:
        kind, where, why = _WHERE_IT_COMES_FROM.get(
            name, (NEEDS_AUTHORSHIP, f"clinical_cases._case({name}=...)",
                   "this module declares nothing for it: it appeared in the constructor after this was written"))
        entry = {"argument": name, "class": kind, "meaning": GAP_CLASS_MEANING[kind],
                 "where_its_value_lives": where, "why": why}
        if kind == SUPPLIED:
            entry["value_the_specification_carries"] = family
        if kind == CONSTRAINED and name == "actions":
            entry["the_set_it_must_come_from"] = list(specification.get("definitive_actions_modelled") or ())
        fields.append(entry)
    counts = {kind: len([item for item in fields if item["class"] == kind]) for kind in GAP_CLASSES}
    return {
        "schema": "executable_case_gap_v1",
        "constructor": contract["constructor"],
        "required_arguments": len(contract["required"]),
        "fields": fields, "counts": counts,
        "physiology": _physiology_note(family),
        "optional_arguments_of_this_family": _family_optionals(family, contract["optional"]),
        "what_this_is_not": ("A measurement of distance, not a plan to cover it. Writing these fields is clinical "
                             "authorship: the separate generation step proposes them and a clinician validates "
                             "them, and neither happens here."),
    }


def _physiology_note(family: Any) -> dict:
    """Whether the physiology an executable case of this family needs already exists -- said plainly."""
    import clinical_cases
    known = str(family) in clinical_cases.FAMILIES
    return {
        "family": family, "modelled_by_this_engine": known,
        "statement": (("The physiology of this family exists: family_engine already runs it, and a new case of it "
                       "needs no new physiology -- only the clinical content above.") if known else
                      ("The physiology of this family DOES NOT EXIST in this simulator. A case here cannot be "
                       "written at all until family_engine models it, which is physiology work and a separate "
                       "authorization.")),
        "engine": "family_engine (the only runtime authority today)",
    }


def _family_optionals(family: Any, optional: list) -> dict:
    """Which optional constructor arguments the cases of this family actually use, measured over the bank."""
    import clinical_cases
    variants = list((clinical_cases.FAMILIES.get(str(family)) or {}).get("variants") or ())
    used = sorted({key for variant in variants for key in (dict(variant.get("engine") or {}))
                   if key in set(optional)})
    return {"declared_by_the_constructor": list(optional), "used_by_this_family": used,
            "read_from": f"clinical_cases.FAMILIES[{family!r}]['variants'][*]['engine']"}


def catalogue_satisfaction(specification: Mapping) -> dict:
    """Could a case that ALREADY EXISTS satisfy this specification? Measured case by case, with the reason.

    Two different things are checked, and they are never merged: whether the case DECLARES the opportunity this
    competency needs (``case_assessment_bank``, through ``curricular_program.observation_requirements``), and
    whether it SUPPLIES the authored framing the competency's own opportunity sentence names
    (``encounter_framing``). A case that supplies the framing and declares nothing does not satisfy the
    specification: the declaration is what ``observation_opportunities.resolve`` reads.
    """
    import curricular_program as cp
    specification = dict(specification or {})
    if specification.get("schema") != "case_proposal_specification_v1":
        raise SpecificationError("catalogue satisfaction is measured on a case proposal specification")
    needed = dict(specification.get("observation_opportunity") or {})
    cases = []
    for item in needed.get("existing_cases") or ():
        item = dict(item)
        declares = item.get("declares") != cp.NOT_DECLARED
        supplies = item.get("supplies_the_framing")
        cases.append({
            "id": item.get("id"),
            "declares_the_opportunity": declares,
            "supplies_the_framing_the_opportunity_names": supplies,
            "satisfies_the_specification": bool(declares),
            "why": ("It declares the opportunity, which is what observation_opportunities.resolve reads."
                    if declares else
                    "It declares nothing for this competency, so no encounter of it offers the opportunity by "
                    "declaration." + (" It does supply the authored framing the opportunity names, which is "
                                      "evidence for a faculty decision and not a declaration."
                                      if supplies else "")),
        })
    satisfying = [item["id"] for item in cases if item["satisfies_the_specification"]]
    return {
        "schema": "catalogue_satisfaction_v1",
        "clinical_context": specification.get("clinical_context"),
        "competency": specification.get("competency"),
        "cases": cases,
        "satisfied_by": satisfying,
        "verdict": ("AN_EXISTING_CASE_COULD_SATISFY_IT" if satisfying else
                    "NO_EXISTING_CASE_SATISFIES_IT_TODAY"),
        "framing_the_opportunity_names": needed.get("framing_the_opportunity_names"),
        "supplying_the_framing": [item["id"] for item in cases
                                  if item["supplies_the_framing_the_opportunity_names"]],
        "what_this_is_not": ("Evidence for a faculty decision, case by case. It declares no opportunity and it "
                             "does not say a case is good or bad: a case that satisfies nothing here may be an "
                             "excellent case for another competency."),
    }


def coverage(program: Mapping) -> dict:
    """The WHOLE deterministic road, measured over every competency of a programme in every clinical context.

    WHY A MATRIX. Up to here the road from a competency to a case could be walked one combination at a time, so
    the questions a person actually has to answer -- which competencies can be specified at all, which contexts
    could already satisfy one, how much clinical authorship each case still needs -- were answered by walking it
    by hand and remembering. This walks all of it and reports the numbers.

    Each cell is one competency at ITS OWN training year, as the curriculum assigns it, in one clinical context.
    A cell carries what the two validations would be given: for the CURRICULAR one, how many behaviors the
    encounter must let the resident show, how many are declared gaps, and whether any existing case of that
    context already declares the opportunity; for the CLINICAL one, whether the physiology of that context exists
    at all and how many fields of an executable case still need clinical authorship.

    NO MODEL, NO RANDOMNESS, NO CLOCK. Two runs give the same bytes, and a test compares them. It generates
    nothing, reviews nothing, validates nothing and approves nothing.
    """
    import clinical_cases
    import curricular_program as cp
    program = dict(program)
    families = sorted(clinical_cases.FAMILIES)
    cells, failures = [], []
    for entry in program.get("competencies") or ():
        code = entry["code"]
        level = entry.get("training_year")
        for family in families:
            try:
                found = bridge(program, code, training_level=level, family=family)
            except (cp.ProgramError, SpecificationError) as refused:
                failures.append({"competency": code, "family": family, "refused": str(refused)})
                continue
            specification = found["specification"]
            satisfaction = found["catalogue_satisfaction"]
            gap = found["executable_case_gap"]
            cells.append({
                "competency": code, "training_level": level, "family": family,
                "specification_state": found["completeness"]["state"],
                "specification_digest": found["digest"]["digest"],
                # what the CURRICULAR review would be given
                "behaviors_to_observe": len(specification["behaviors_to_observe"]),
                "behaviors_that_cannot_be_observed_yet": len(
                    specification["behaviors_that_cannot_be_observed_yet"]),
                "existing_cases": len(specification["existing_cases"]),
                "an_existing_case_could_satisfy_it": bool(satisfaction["satisfied_by"]),
                "cases_supplying_the_framing": len(satisfaction["supplying_the_framing"]),
                # what the CLINICAL validation would be given
                "physiology_exists": gap["physiology"]["modelled_by_this_engine"],
                "fields_needing_clinical_authorship": gap["counts"][NEEDS_AUTHORSHIP],
                "fields_the_specification_supplies": gap["counts"][SUPPLIED],
                "fields_the_specification_constrains": gap["counts"][CONSTRAINED],
            })
    complete = [item for item in cells if item["specification_state"] == COMPLETE]
    satisfied = [item for item in complete if item["an_existing_case_could_satisfy_it"]]
    behaviors = sum(len(entry["behaviors"]) for entry in program.get("competencies") or ())
    return {
        "schema": "case_specification_coverage_v1",
        "program_id": program.get("program_id"), "document_state": program.get("document_state"),
        "competencies": len(program.get("competencies") or ()), "clinical_contexts": len(families),
        "combinations": len(cells) + len(failures),
        "cells": cells, "refused": failures,
        "totals": {
            "specifications_built": len(cells),
            "specifications_complete": len(complete),
            "specifications_incomplete": len(cells) - len(complete),
            "combinations_an_existing_case_could_satisfy": len(satisfied),
            "combinations_needing_a_new_case": len(complete) - len(satisfied),
            "contexts_whose_physiology_exists": len({item["family"] for item in cells
                                                     if item["physiology_exists"]}),
            "behaviors_declared": behaviors,
            "behaviors_bound": program.get("bound"),
            "behaviors_that_are_gaps": len(program.get("mechanism_gaps") or ()),
            "distinct_specification_digests": len({item["specification_digest"] for item in cells}),
        },
        "clinical_authorship": _authorship_spread(cells),
        "declared_opportunities": _declared_opportunities(program),
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "usable_with_residents": False,
        "approval": NOT_APPROVED_FOR_ASSESSMENT,
        "what_this_is_not": ("A map of the ground, not a plan and not a judgment. No case is specified for use, no "
                            "competency is assessed, no context is chosen, and a combination that no existing "
                            "case satisfies is not a deficiency of anything: it is a case nobody has written."),
    }


def _declared_opportunities(program: Mapping) -> dict:
    """WHY no existing case satisfies a specification, measured rather than guessed.

    ``observation_opportunities.resolve`` reads the opportunity a case DECLARED and froze with the encounter. The
    case bank declares opportunities under its own objective codes, and a programme's competencies are the
    curriculum's challenge ids. This measures whether those two vocabularies meet at all -- and on 2026-12-21 they
    do not meet anywhere.

    It is not a finding about the cases. A case that declares nothing for a decision competency may be an
    excellent case: declaring an opportunity is a faculty decision, case by case, and nothing here takes one.
    """
    import case_assessment_bank
    declared: dict = {}
    for case_id, case in case_assessment_bank.CASES.items():
        for code in dict(case.get("objectives") or {}):
            declared.setdefault(str(code), []).append(str(case_id))
    codes = {str(entry["code"]) for entry in program.get("competencies") or ()}
    shared = sorted(codes & set(declared))
    return {
        "cases_in_the_bank": len(case_assessment_bank.CASES),
        "objective_codes_the_bank_declares": sorted(declared),
        "competency_codes_of_this_programme": sorted(codes),
        "codes_both_vocabularies_share": shared,
        "verdict": ("SOME_CASES_DECLARE_AN_OPPORTUNITY_FOR_THIS_PROGRAMME" if shared else
                    "NO_CASE_OF_THE_BANK_DECLARES_AN_OPPORTUNITY_FOR_ANY_COMPETENCY_OF_THIS_PROGRAMME"),
        "what_it_means": ("Only a declared opportunity is what observation_opportunities.resolve reads. Where the "
                          "two vocabularies do not meet, no existing case satisfies a specification by "
                          "declaration -- which is a decision nobody has taken, not a defect of any case."),
        "read_from": "case_assessment_bank.CASES[*]['objectives'], curriculum.CHALLENGES",
    }


def _authorship_spread(cells: list) -> dict:
    """How much clinical authorship a case still needs, over the cells that were built. Measured, not estimated."""
    counts = sorted({item["fields_needing_clinical_authorship"] for item in cells})
    return {"fields_needing_clinical_authorship": counts,
            "same_for_every_combination": len(counts) == 1,
            "why": ("The specification supplies the family and constrains the identifier and the definitive "
                    "actions; everything else of an executable case is clinical content, and no competency or "
                    "context changes that. The number is a property of the case CONSTRUCTOR, read from its "
                    "signature, and not of the competency."),
            "read_from": "clinical_cases._case, through executable_case_requirements()"}


def bridge(program: Mapping, competency_code: str, *, training_level: Any, family: str) -> dict:
    """The whole deterministic road: competency + level + context -> specification, measured, with its digest.

    No model, no randomness, no clock. Everything is a pure function of the declared programme, the curriculum
    this repository already verified and the case bank, so two runs give the same bytes.
    """
    import curricular_program as cp
    specification = cp.propose(program, competency_code, training_level=training_level, family=family)
    return {
        "schema": "case_specification_bridge_v1",
        "specification": specification,
        "digest": digest(specification),
        "completeness": completeness(specification),
        "executable_case_gap": executable_case_gap(specification),
        "catalogue_satisfaction": catalogue_satisfaction(specification),
        "deterministic": {"model_calls": 0, "random": False, "clock": False,
                          "note": ("Zero model calls in THIS bridge. It is not a statement about the cost of the "
                                   "separate generation step, which is not run here.")},
        "usable_with_residents": False,
        "what_this_is_not": ("The distance between a competency and a runnable case, measured. It writes no case, "
                             "declares no opportunity, approves no framework and reaches no resident."),
    }
