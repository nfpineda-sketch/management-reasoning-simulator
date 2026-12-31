"""FD-CT-19: the flow that brings an official curricular document into the simulator, stage by stage.

THE FLOW, and nothing is skipped:

    1 · document       the official document is DECLARED: organization, title, version, URL, the date someone
                       verified it, its page convention and the specialty it belongs to.
    2 · competencies   its competencies are structured: code, label and where in the document each one is.
    3 · behaviors      the observable behaviors of each competency, each with its own locator.
    4 · capabilities   each behavior is bound to what the simulator can RECORD, through the same lexicon the
                       curriculum already in this repository uses (``curricular_behaviors``).
    5 · mechanisms     what the simulator would still need: a behavior nothing can record is a MECHANISM GAP, and
                       the clinical contexts that exist today are the families this repository already models.
    6 · proposal       the inputs a case proposal needs -- a competency, a training stage and a clinical context.
                       This module assembles those inputs and STOPS: generating a case is a separate step, it uses
                       a language model, and it is not authorized here.

WHAT IS REUSED. Everything: ``competency_mapping`` for the shape of a source document and for the curriculum this
repository already verified, ``curricular_behaviors`` for the binding and the four states, ``curricular_sources``
for turning a programme into a readable framework, ``clinical_cases.FAMILIES`` for the clinical contexts, and
``observation_opportunities`` for whether an encounter offered a chance. This module builds no catalog of its own.

WHAT IT NEVER DOES. It does not approve a document, does not turn a competency into a score, does not decide that
a family serves a competency -- that is a faculty decision it records, not one it makes -- and it does not
generate anything.
"""
from __future__ import annotations

import re
from typing import Any, Mapping, Sequence

import curricular_behaviors as cb
import curricular_sources as cs

#: The stages, named so a reader can see where a programme stopped.
STAGES = ("document", "competencies", "behaviors", "capabilities", "mechanisms", "proposal")

#: What a document must say before anything is built from it. ``verified_on`` and ``verified_by`` are required
#: because this repository's own source table carries them: a document nobody verified is not a source.
DOCUMENT_FIELDS = ("organization", "document", "version", "url", "verified_on", "verified_by", "specialty",
                   "page_convention")

#: Whether the document behind a programme was verified against the official text. Declared with the DOCUMENT, not
#: by whoever happens to build the programme (2026-12-21).
#:
#: WHY IT LIVES HERE. ``verified_by`` and ``verified_on`` are required strings, and a declaration can satisfy both
#: with "nobody" and "never" -- which is exactly what an honest provisional sample says. Until today the refusal to
#: read a real encounter's evidence depended on ``document_state``, and only ``curricular_registry`` set it: a
#: programme declared straight through this module carried no state, ``framework_of`` emitted no
#: ``may_read_evidence``, and ``curricular_view.interpret`` -- which refuses only an explicit ``False`` -- read a
#: real encounter against a curriculum nobody had verified. Measured, not supposed. So the state is part of the
#: DOCUMENT, it defaults to NOT_VERIFIED, and ``framework_of`` now always emits the answer: the negative travels
#: inside the framework, never in the caller.
VERIFIED = "VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT"
NOT_VERIFIED = "NOT_VERIFIED_AGAINST_AN_OFFICIAL_DOCUMENT"
PROVISIONAL = "PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM"
DOCUMENT_STATES = (VERIFIED, NOT_VERIFIED, PROVISIONAL)

#: Only this one lets a framework read a real encounter's evidence. The other two are two different reasons not to,
#: and neither is a degree of the first.
MAY_READ_EVIDENCE = (VERIFIED,)

#: Until a faculty decision says otherwise. It travels with everything built here.
NOT_APPROVED = cs.NOT_APPROVED


def may_read_evidence(document_state: Any) -> bool:
    """Whether a document in this state may be used to read a real encounter's evidence. Fail closed: anything
    that is not an affirmative verification is a no, including nothing at all."""
    return str(document_state or "") in MAY_READ_EVIDENCE


#: The shape of a verification date. It is the SAME shape this repository already requires in two other places --
#: ``curricular_intake._a_date`` (which is stricter still: it also refuses a date in the future) and
#: ``curricular_registry.approval_decision_of``, which refuses a faculty decision whose ``decided_on`` is not
#: ``AAAA-MM-DD``. It is required HERE because this is the gate that decides ``may_read_evidence``, and until
#: 2026-12-31 it asked only that the field be non-empty: the two provisional declarations of the adaptability test
#: carry ``verified_on="not verified"``, which is a non-empty string, so a declaration could claim ``VERIFIED``
#: with a sentence that denies its own verification and buy the right to read a real encounter's evidence.
#: Measured, not supposed. This narrows that claim and nothing else; it does not read the document, it does not
#: judge who signed it, and no declaration of this repository changed state because of it.
_VERIFICATION_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def verification_date_problem(value: Any) -> str | None:
    """Why this is not a verification date, or ``None``. Form only: whether the date is TRUE is not measurable
    here, and nothing in this repository pretends otherwise."""
    said = str(value or "").strip()
    if not said:
        return "a verification needs its date"
    if not _VERIFICATION_DATE.match(said):
        return (f"verified_on is a date in AAAA-MM-DD: {said!r} is not one. A declaration that claims {VERIFIED} "
                f"with a sentence in place of a date is claiming a verification it also denies")
    return None


class ProgramError(ValueError):
    """A programme that cannot be declared as this flow requires."""


def declare_document(*, document_state: str = NOT_VERIFIED, **fields: Any) -> dict:
    """Stage 1. The official document, as this repository already records one (``competency_mapping.SOURCES``).

    ``document_state`` is declared HERE, with the document, and defaults to ``NOT_VERIFIED``: a declaration that
    does not claim an affirmative verification does not get one by omission, and from that default nothing can
    read a real encounter's evidence by any route.
    """
    missing = [name for name in DOCUMENT_FIELDS if not str(fields.get(name) or "").strip()]
    if missing:
        raise ProgramError(f"a curricular document needs {', '.join(missing)}")
    if str(document_state) not in DOCUMENT_STATES:
        raise ProgramError(f"{document_state!r} is not a document state: {', '.join(DOCUMENT_STATES)}")
    if str(document_state) == VERIFIED:
        problem = verification_date_problem(fields.get("verified_on"))
        if problem:
            raise ProgramError(problem)
    return {name: str(fields[name]).strip() for name in DOCUMENT_FIELDS} | {
        "stage": STAGES[0], "approval": NOT_APPROVED, "document_state": str(document_state),
        "may_read_evidence": may_read_evidence(document_state),
        "what_it_is_not": ("A declared document. Declaring it does not approve its competencies as assessment "
                           "criteria, and does not make this simulator able to observe them."),
    }


def declare_competency(code: str, label: str, locator: str, behaviors: Sequence[Mapping]) -> dict:
    """Stages 2 and 3. One competency and its observable behaviors, each with where it is in the document."""
    if not str(code or "").strip() or not str(label or "").strip():
        raise ProgramError("a competency needs a code and a label")
    found = []
    for item in behaviors or ():
        item = dict(item or {})
        if not str(item.get("behavior") or "").strip():
            raise ProgramError(f"{code}: a behavior needs its text, as the document words it")
        found.append({"behavior": str(item["behavior"]).strip(),
                      "locator": str(item.get("locator") or "").strip() or None})
    if not found:
        raise ProgramError(f"{code}: a competency with no observable behavior cannot be observed")
    return {"code": str(code).strip(), "label": str(label).strip(), "locator": str(locator or "").strip() or None,
            "behaviors": found}


def _bind(competency: Mapping, index: int) -> list:
    """Stage 4. Each behavior against what the simulator can record, through the shared lexicon.

    2026-12-28 (`TD-531` resuelta): esto era una TERCERA derivación de la vinculación, al lado de
    `curricular_behaviors.bindings_of` y de `curricular_gap_kind`, y por eso los conteos del programa no coincidían
    con los de la lectura. Ahora aplica la **misma** regla de clases de observación: un comportamiento que pretende
    observar razonamiento no queda ligado por un campo de ejecución o de prioridad. El léxico sigue siendo uno solo.
    """
    bound = []
    for order, item in enumerate(competency["behaviors"], start=1):
        paths, phrases = cb.match(item["behavior"])
        evidence = [path for path in paths if not cb._is_context(path)]
        context = [path for path in paths if cb._is_context(path)]
        kinds = cb.observation_kinds(item["behavior"])
        split = cb.requirement_of(evidence, kinds)
        bound.append({"behavior_id": f"{competency['code']}·b{order}", "behavior": item["behavior"],
                      "locator": item["locator"], "reads": evidence, "context": context,
                      "matched_phrases": list(phrases),
                      "observation_kinds": list(kinds),
                      "reads_required": list(split["required"]),
                      "reads_corroborating": list(split["corroborating"]),
                      "missing_evidence_for": list(split["missing_for"]),
                      "would_carry_it": list(split["would_carry_it"]),
                      # 2026-12-31 (`TD-842`): `requirement_of` ya lo calcula y esta derivación lo DESCARTABA,
                      # mientras `curricular_behaviors.bindings_of` sí lo llevaba. Las dos derivaciones de la misma
                      # partición tienen que llevar los mismos campos, o una ruta puede afirmar lo que la otra
                      # declara sin sostén: es la clase que la frase pretende y que ningún campo ligado cubre.
                      "uncovered_kinds": list(split.get("uncovered_kinds") or ()),
                      "bound": bool(split["required"]) if kinds else bool(evidence),
                      "source": cb.DURING_THE_ENCOUNTER, "approval": cb.PROPOSED})
    return bound


def clinical_contexts() -> list:
    """The clinical contexts this simulator models today. Which one serves a competency is a faculty decision."""
    import clinical_cases
    return [{"family": name, "label": str(family.get("label") or name),
             "variants": len(family.get("variants") or {})}
            for name, family in sorted(clinical_cases.FAMILIES.items())]


def _gap(item: Mapping) -> dict:
    """One behavior nothing binds, with WHY. A gap this repository has already examined carries its own declared
    reason, its class and what would close it; one nobody has examined says exactly that, and never more."""
    declared = cb.declared_gap(item["behavior_id"], item)
    return {"behavior_id": item["behavior_id"], "behavior": item["behavior"], "declared_gap": declared,
            "observation_kinds": list(item.get("observation_kinds") or ()),
            "missing_evidence_for": list(item.get("missing_evidence_for") or ()),
            "reads_corroborating": list(item.get("reads_corroborating") or ()),
            "would_carry_it": list(item.get("would_carry_it") or ()),
            "why": declared["why"] if declared else
                   ("Only what the encounter produced is bound to it, which is never evidence of the resident's "
                    "own conduct." if item["context"] else
                    "Nothing this simulator records is bound to it yet.")}


def build(document: Mapping, competencies: Sequence[Mapping]) -> dict:
    """Stages 1 to 5: a declared programme, with every behavior bound or named as a gap."""
    if not competencies:
        raise ProgramError("a programme needs at least one competency")
    entries = []
    for index, competency in enumerate(competencies):
        competency = dict(competency)
        entries.append({**competency, "bindings": _bind(competency, index)})
    behaviors = [item for entry in entries for item in entry["bindings"]]
    gaps = [_gap(item) for item in behaviors if not item["bound"]]
    document = dict(document)
    return {
        "schema": "curricular_program_v1", "stage": STAGES[4],
        # the document's own verification state becomes the programme's, so that no builder has to remember to
        # set it and no programme can reach the reading layer without one
        "document_state": document.get("document_state") or NOT_VERIFIED,
        "document": document, "competencies": entries,
        "behaviors": len(behaviors), "bound": len([item for item in behaviors if item["bound"]]),
        # stage 5: what the simulator would have to be able to record or show for the rest
        "mechanism_gaps": gaps,
        "clinical_contexts": clinical_contexts(),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("A declared programme. No competency here is an assessment criterion, no behavior is "
                            "scored, and which clinical context serves which competency is a faculty decision "
                            "this records rather than makes."),
    }


def framework_of(program: Mapping, *, training_stage: str = "", rotation: str = ""):
    """The programme as a framework that can READ a Management Trace, through the existing curricular layer.

    Only the bound behaviors become criteria; the gaps travel as ``not_yet_readable``, apart, as they must.
    """
    program = dict(program)
    document = dict(program.get("document") or {})
    # fail closed: a programme that declares no state is NOT verified, whoever built it
    state = str(program.get("document_state") or document.get("document_state") or NOT_VERIFIED)
    criteria = [{"id": item["behavior_id"], "label": item["behavior"][:60],
                 "question": item["behavior"], "reads": item["reads"]}
                for entry in program.get("competencies") or () for item in entry["bindings"] if item["bound"]]
    if not criteria:
        raise ProgramError("no behavior of this programme can be read from a Management Trace yet")
    return cs.framework_from_declaration({
        "id": f"PROGRAM::{document.get('organization', 'unknown')}::{document.get('version', '0')}",
        "label": f"{document.get('document', 'A curricular document')} · {document.get('specialty', '')}".strip(),
        "specialty": document.get("specialty") or "unspecified",
        "training_stage": training_stage or None, "rotation": rotation or None,
        # The programme's own verification state travels INTO the framework -- ALWAYS, and not only when a caller
        # remembered to declare one. ``may_read_evidence`` is computed from the state here, so the reading layer
        # refuses an unverified curriculum wherever the framework reaches it and there is no route around it.
        "source": {key: value for key, value in document.items() if key in DOCUMENT_FIELDS}
                  | {"document_state": state, "may_read_evidence": may_read_evidence(state)},
        "note": "Declared from a curricular document. " + NOT_APPROVED,
        "criteria": criteria,
        "not_yet_readable": [{"evidence_field": item["behavior_id"], "why": item["why"]}
                             for item in program.get("mechanism_gaps") or ()],
    })


#: What a case says about an objective's opportunity, when it says nothing at all. The three states that ARE said
#: are the repository's own (``observation_opportunities.STATES``) and are never rewritten here.
NOT_DECLARED = "the case declares nothing for this competency"


def observation_requirements(program: Mapping, competency_code: str, *, family: str) -> dict:
    """The missing step between a behavior and a case: WHAT AN ENCOUNTER WOULD NEED for this competency to have a
    real opportunity, measured against the cases that already exist.

    Three things, none of them decided here:

    * by which rule an encounter can get the opportunity at all (``observation_opportunities``: the encounter
      generated for the challenge, a declaration frozen with the encounter, or the transition);
    * what each existing case of that context declares for this competency today -- which for a decision challenge
      is, so far, nothing;
    * which part of the encounter's authored FRAMING the competency's own opportunity sentence names, and which of
      those cases supply it (``encounter_framing``).

    It declares no opportunity: that is a faculty decision, case by case, and this hands over the evidence for it.
    """
    import case_assessment_bank
    import clinical_cases
    import competency_mapping
    import encounter_framing
    import observation_opportunities
    program = dict(program)
    entry = next((item for item in program.get("competencies") or ()
                  if item["code"] == str(competency_code)), None)
    if entry is None:
        raise ProgramError(f"{competency_code!r} is not a competency of this programme")
    if str(family) not in {item["family"] for item in program.get("clinical_contexts") or ()}:
        raise ProgramError(f"{family!r} is not a clinical context this simulator models")
    variants = list((clinical_cases.FAMILIES.get(str(family)) or {}).get("variants") or ())
    mapping = dict(competency_mapping.CHALLENGE_MAPPINGS.get(str(competency_code)) or {})
    opportunity_text = str(mapping.get("opportunity") or "")
    element = encounter_framing.element_named_in(opportunity_text) if opportunity_text else None
    declared = []
    for variant in variants:
        case_id = str(variant.get("id"))
        said = dict((case_assessment_bank.CASES.get(case_id) or {}).get("objectives") or {})
        found = dict(said.get(str(competency_code)) or {})
        state = {"encounter_spec": {"clinical_case": clinical_cases.variant_by_id(case_id)}}
        framing = encounter_framing.framing_of(state)
        declared.append({
            "id": case_id,
            "declares": found.get("opportunity") or NOT_DECLARED,
            # and, when the competency's own words name a piece of the framing, whether this case supplies it
            "supplies_the_framing": (None if element is None else
                                     element in list(framing.get("supplied") or ())),
        })
    return {
        "schema": "observation_requirements_v1",
        "competency": {"code": entry["code"], "label": entry["label"]},
        "opportunity_as_the_curriculum_states_it": opportunity_text or None,
        "the_case_must_declare": {"opportunity": list(observation_opportunities.STATES),
                                  "when_yes": list(observation_opportunities._NEEDS["yes"]),
                                  "when_no": list(observation_opportunities._NEEDS["no"])},
        "how_an_encounter_can_get_it": [
            {"rule": "generation_target",
             "means": "the encounter was generated for this challenge, so it offers it by construction"},
            {"rule": "declared",
             "means": "the case declared it, and that declaration was frozen WITH the encounter"},
            {"rule": "transition_fallback",
             "means": "nobody declared it; the rule that applied before declarations existed still holds, and it "
                      "opens nothing that was not open before"},
        ],
        "framing_the_opportunity_names": element,
        "existing_cases": declared,
        "approval": NOT_APPROVED,
        "what_this_is_not": ("The evidence for deciding whether these cases offer this competency. It declares no "
                            "opportunity: a declaration is a faculty decision, case by case, and this takes none."),
    }


def propose(program: Mapping, competency_code: str, *, training_level: Any, family: str) -> dict:
    """Stage 6, in full: a case proposal SPECIFICATION, built deterministically and with no model call.

    It is not a case and not prose. It says, for one competency at one training level in one clinical context:
    which behaviors the encounter would have to let a resident show and in which fields of the record each one
    would appear; which cases of that family already exist and which definitive actions the family already models;
    what the case would have to DECLARE for the opportunity to count, in the repository's own words
    (``observation_opportunities``); and which behaviors could not be observed even so.

    Writing the case itself -- its narrative, its findings, its physiology -- is the separate step this stops
    before, and clinical validation comes before any case reaches a resident.
    """
    import clinical_cases
    import observation_opportunities
    brief = proposal_inputs(program, competency_code, training_stage=str(training_level), family=family)
    variants = list((clinical_cases.FAMILIES.get(str(family)) or {}).get("variants") or ())
    modelled = sorted({action for variant in variants
                       for action in (dict(variant.get("engine") or {}).get("definitive_actions") or ())})
    return {**brief, "schema": "case_proposal_specification_v1",
            "training_level": training_level,
            "existing_cases": [{"id": variant.get("id"),
                                "family": dict(variant.get("engine") or {}).get("family")}
                               for variant in variants],
            # what this family already models, read from the cases themselves
            "definitive_actions_modelled": modelled,
            # and what a case must declare for the opportunity to count, in the repository's own vocabulary
            "the_case_must_declare": {"opportunity": list(observation_opportunities.STATES),
                                      "when_yes": list(observation_opportunities._NEEDS["yes"]),
                                      "when_no": list(observation_opportunities._NEEDS["no"])},
            # the step between a behavior and a case: by which rule an encounter can get this opportunity, what
            # the existing cases declare for it today, and which part of the authored framing it names
            "observation_opportunity": observation_requirements(program, competency_code, family=family),
            "what_this_is_not": ("A specification, not a case. The narrative, the findings and the physiology are "
                                "written in the separate step this stops before, and clinical validation comes "
                                "before any case reaches a resident.")}


def proposal_inputs(program: Mapping, competency_code: str, *, training_stage: str, family: str) -> dict:
    """Stage 6. Everything a case proposal would need, assembled -- and the proposal itself NOT made.

    Generating a case is a separate step that uses a language model and is not authorized here. What this returns
    is the brief such a step would be given, so that the decision to take that step is made with it in hand.
    """
    program = dict(program)
    entry = next((item for item in program.get("competencies") or ()
                  if item["code"] == str(competency_code)), None)
    if entry is None:
        raise ProgramError(f"{competency_code!r} is not a competency of this programme")
    contexts = {item["family"]: item for item in program.get("clinical_contexts") or ()}
    if str(family) not in contexts:
        raise ProgramError(f"{family!r} is not a clinical context this simulator models")
    bound = [item for item in entry["bindings"] if item["bound"]]
    # The document travels with its VERIFICATION, not only with its identity (2026-12-21, FD-CURR-02).
    #
    # WHY. ``case_specification.REQUIRED_FIELDS`` already justifies requiring ``document`` like this: "the
    # curricular review ... cannot confirm a competency whose document nobody verified". And until today the
    # specification carried exactly the eight DOCUMENT_FIELDS and dropped the state: ``verified_on`` could read
    # "not verified" and ``verified_by`` "nobody: this is the adaptability test, not a source", both non-empty
    # strings, so completeness saw a field that was filled in. Measured: the provisional programme of the
    # adaptability test produced a COMPLETE specification and started a case pipeline. The state is machine
    # readable from here on, and the requirement this repository had already written down can be enforced.
    document = dict(program.get("document") or {})
    state = str(program.get("document_state") or document.get("document_state") or NOT_VERIFIED)
    return {
        "schema": "case_proposal_inputs_v1", "stage": STAGES[5],
        "document": {key: value for key, value in document.items() if key in DOCUMENT_FIELDS}
                    | {"document_state": state, "may_read_evidence": may_read_evidence(state)},
        # De `clinical-encounter-v0.13`: la propuesta nombra SU programa, para que quien la reciba no tenga
        # que volver a buscarlo. El estado del documento ya viaja arriba, dentro del bloque `document`.
        "program_id": program.get("program_id"),
        "competency": {"code": entry["code"], "label": entry["label"], "locator": entry.get("locator")},
        "training_stage": str(training_stage),
        "clinical_context": contexts[str(family)],
        "behaviors_to_observe": [{"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                                  # lo que EXIGE evidencia; lo corroborante va aparte y nunca vuelve observado nada
                                  "records_in": list(item.get("reads_required") or item["reads"]),
                                  "corroborated_by": list(item.get("reads_corroborating") or ()),
                                  "observation_kinds": list(item.get("observation_kinds") or ())}
                                 for item in bound],
        "behaviors_that_cannot_be_observed_yet": [
            {"behavior_id": item["behavior_id"], "behavior": item["behavior"],
             # whoever reads this brief has to know WHY, not only that something is missing
             "declared_gap": cb.declared_gap(item["behavior_id"], item)}
            for item in entry["bindings"] if not item["bound"]],
        "approval": NOT_APPROVED,
        "generation": ("NOT PERFORMED HERE. Generating a case proposal from these inputs uses a language model and "
                       "is a separate, authorized step. Clinical validation of any proposed case comes before it "
                       "can be used with a resident."),
    }
