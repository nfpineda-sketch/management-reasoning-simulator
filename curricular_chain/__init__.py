"""FD-CURR5: the specialty-independent CURRICULAR CHAIN, link by link, with each link's state.

THE COMMISSION (faculty, 2026-12-22, literal): «Continúa construyendo una **arquitectura curricular independiente
de la especialidad**. La estructura debe permitir: **documento oficial -> competencia -> comportamiento observable
-> oportunidad clínica -> evidencia del Management Trace -> retroalimentación formativa**.»

WHAT THIS PACKAGE IS. The six links, named as the commission names them, each one RESOLVED against what the
repository already has, and each one carrying its own state -- present, missing and declared, or refused by a
guard. Nothing here writes a curriculum, verifies a document, declares an opportunity or approves a framework: the
five links before the last are read from the modules that already own them, and the sixth -- the formative
feedback -- is the only one this package adds.

WHY A PACKAGE AND NOT A ROOT MODULE. ``test_integration_cost_analysis.application_modules`` globs the root's
``*.py``; every root module moves the generated call graph of ``docs/PHASE3_INTEGRATION_COST.md`` (``TD-367``).
A package is not globbed, so this layer costs that document nothing. It is also the honest shape: these six links
are one subject.

WHAT THE SIXTH LINK IS, AND WHAT IT IS NOT. ``formative_feedback`` composes, for each observable behavior, one
sentence out of a DECLARED phrase book over the record's own evidence. It is composition, not writing: the same
discipline the synthetic narrative uses. It never scores, never ranks, never names a level, never says what the
resident should have done, and ``feedback_problems`` enforces that over the composed text with the repository's
own forbidden-claim list. A reading is evidence a person interprets; the person decides.

AND IT REACHES NOBODY YET. No framework is approved as a formative reading framework (``E-C1``), so
``may_be_shown`` is False for every programme this registry declares, and the package says so where the feedback
is, not only in a document.

NO MODEL, NO NETWORK, NO SPEND. Measured over the AST of every module of this package by
``test_curricular_chain_analysis.deterministic_and_free``.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import clinical_trace as ct
import curricular_behaviors as cb
import curricular_registry as cr
import curricular_sources as cs

VERSION = "CURR5-CHAIN-1"
NOT_APPROVED = cs.NOT_APPROVED

# == the six links, in the commission's own order ==================================================================
DOCUMENT = "OFFICIAL_DOCUMENT"
COMPETENCY = "COMPETENCY"
BEHAVIOR = "OBSERVABLE_BEHAVIOR"
OPPORTUNITY = "CLINICAL_OPPORTUNITY"
EVIDENCE = "MANAGEMENT_TRACE_EVIDENCE"
FEEDBACK = "FORMATIVE_FEEDBACK"
LINKS = (DOCUMENT, COMPETENCY, BEHAVIOR, OPPORTUNITY, EVIDENCE, FEEDBACK)

#: Which module of this repository OWNS each link. The chain resolves; it does not re-implement.
OWNED_BY = {
    DOCUMENT: "competency_mapping.SOURCES / curricular_program.declare_document",
    COMPETENCY: "curricular_registry.<programme>() / curricular_program.declare_competency",
    BEHAVIOR: "curricular_behaviors.bindings_of",
    OPPORTUNITY: "observation_opportunities.resolve",
    EVIDENCE: "clinical_trace.read + curricular_behaviors.classify",
    FEEDBACK: "curricular_chain.formative_feedback (this package)",
}

#: What each link needs before it can be resolved at all, and WHO can supply it. A machine supplies none of the
#: first link's fields: that is the whole point of the human verification list (``curricular_chain.verification``).
SUPPLIED_BY = {
    DOCUMENT: "a person with the official document in hand, and a faculty decision about which document it is",
    COMPETENCY: "the document, once verified: its code, its locator and its own words",
    BEHAVIOR: "the repository's binding lexicon, over the competency's observable behaviors",
    OPPORTUNITY: "a faculty decision, case by case, or the encounter's own generation target",
    EVIDENCE: "the encounter's recorded events, and nothing else",
    FEEDBACK: "this package, composed from the evidence; shown to nobody until a framework is approved",
}

#: The three states a link can be in. They are not degrees of one thing: a link REFUSED by a guard is not a link
#: whose material is missing, and neither is a link that resolved.
PRESENT = "RESOLVED_WITH_ITS_EVIDENCE"
MISSING = "NOT_SUPPLIED_AND_DECLARED_MISSING"
REFUSED = "REFUSED_BY_A_GUARD_OF_THIS_REPOSITORY"
LINK_STATES = (PRESENT, MISSING, REFUSED)

LINK_STATE_MEANING = {
    PRESENT: "The link resolved, and what it resolved to travels with it.",
    MISSING: ("Nobody has supplied what this link needs. It is declared missing, with who can supply it; it is "
              "never read as a failure of anybody."),
    REFUSED: ("A guard of this repository refuses this link as things stand -- an unverified document, an "
              "unapproved framework. The guard is the answer, and this layer does not work around it."),
}


class ChainError(ValueError):
    """A chain that cannot be resolved as asked: an unknown programme, competency or link."""


def _link(name: str, state: str, *, why: str, **rest: Any) -> dict:
    if state not in LINK_STATES:
        raise ChainError(f"{state!r} is not a state of a link")
    return {"link": name, "state": state, "why": why, "owned_by": OWNED_BY[name],
            "supplied_by": SUPPLIED_BY[name], "meaning": LINK_STATE_MEANING[state], **rest}


# == link 1 · the official document ================================================================================
def document_link(program: Mapping) -> dict:
    """The document behind this programme, and whether anybody verified it.

    ``may_read_evidence`` is the guard: a programme whose document nobody opened may not be read against a real
    encounter, and that refusal travels INSIDE the programme (``curricular_registry.may_read_evidence``). This link
    reads it; it never overrides it.
    """
    program = dict(program or {})
    document = dict(program.get("document") or {})
    verified = cr.may_read_evidence(program)
    body = {"organization": document.get("organization"), "document": document.get("document"),
            "version": document.get("version"), "url": document.get("url"),
            "page_convention": document.get("page_convention"),
            "verified_on": document.get("verified_on"), "verified_by": document.get("verified_by"),
            "document_state": program.get("document_state"),
            "documents_of_the_programme": sorted(dict(program.get("documents") or {})),
            "scope_the_document_declares_of_itself": program.get("scope_the_document_declares_of_itself")}
    if verified:
        return _link(DOCUMENT, PRESENT, why="Its document was verified against the official text, on the date the "
                                            "source table records.", document=body)
    return _link(DOCUMENT, REFUSED,
                 why=(f"{program.get('program_id')} carries {program.get('document_state')}: nobody has obtained or "
                      f"verified its official document, so it may not be read against any real encounter."),
                 document=body, what_is_missing="see curricular_chain.verification for the field-by-field list")


# == link 2 · the competency =======================================================================================
def competency_link(program: Mapping, competency_code: str) -> dict:
    """One competency of this programme, with its codes, its locator and its training level."""
    program = dict(program or {})
    entry = next((item for item in program.get("competencies") or ()
                  if str(item.get("code")) == str(competency_code)), None)
    if entry is None:
        raise ChainError(f"{competency_code!r} is not a competency of {program.get('program_id')!r}")
    return _link(COMPETENCY, PRESENT,
                 why="Declared by the programme, with the locator of the document it was read from.",
                 competency={"code": entry["code"], "label": entry["label"], "locator": entry.get("locator"),
                             "codes": list(entry.get("codes") or ()),
                             "frameworks": list(entry.get("frameworks") or ()),
                             "training_year": entry.get("training_year"),
                             "assessment_limitation": entry.get("assessment_limitation"),
                             "behaviors": len(entry.get("bindings") or ())})


# == link 3 · the observable behaviors =============================================================================
def behavior_link(program: Mapping, competency_code: str) -> dict:
    """Every observable behavior of this competency, bound to the fields of the record or declared a gap.

    The bindings are the PROGRAMME's own (``curricular_program._bind``, through the shared lexicon), not a second
    binding of this package: that is what lets a provisional programme reach this link at all -- its sample
    behaviors are not challenges of ``competency_mapping`` and ``curricular_behaviors.bindings_of`` would refuse
    them. For the reference programme the two are the same list, and the harness measures that instead of assuming
    it (``test_curricular_chain_analysis.bindings_agree``).
    """
    program = dict(program or {})
    entry = next((item for item in program.get("competencies") or ()
                  if str(item.get("code")) == str(competency_code)), None)
    if entry is None:
        raise ChainError(f"{competency_code!r} is not a competency of {program.get('program_id')!r}")
    bindings = [{**dict(item), "declared_gap": (None if item.get("bound")
                                                else cb.declared_gap(item["behavior_id"]))}
                for item in entry.get("bindings") or ()]
    bound = [item for item in bindings if item["bound"]]
    gaps = [item for item in bindings if not item["bound"]]
    state = PRESENT if bound else MISSING
    return _link(BEHAVIOR, state,
                 why=(f"{len(bound)} of {len(bindings)} observable behaviors are bound to fields a Management Trace "
                      f"carries."
                      if bound else
                      "No field of a Management Trace is bound to any of this competency's behaviors yet."),
                 behaviors=[{"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                             "reads": list(item["reads"]), "context": list(item["context"]),
                             "bound": item["bound"], "declared_gap": item.get("declared_gap")}
                            for item in bindings],
                 bound=len(bound), gaps=[item["behavior_id"] for item in gaps])


# == link 4 · the clinical opportunity =============================================================================
#: The three ways an encounter can carry this opportunity, in the words of the module that owns them.
OPPORTUNITY_RULES = ("generation_target", "declared", "transition_fallback")


def opportunity_link(competency_code: str, *, record: Mapping | None = None) -> dict:
    """Whether THIS encounter offered a real opportunity to observe this competency.

    The decision is ``observation_opportunities.resolve``'s and nobody else's: this link reads it. Without a
    record there is no encounter to ask about, and the link is declared missing rather than assumed either way.
    """
    if record is None:
        return _link(OPPORTUNITY, MISSING,
                     why="No encounter was named, so there is nothing to ask about an opportunity in.",
                     rules=list(OPPORTUNITY_RULES))
    import observation_opportunities
    found = observation_opportunities.resolve(str(competency_code), record)
    state = PRESENT if found.get("eligible") else REFUSED
    return _link(OPPORTUNITY, state,
                 why=str(found.get("note") or ""),
                 opportunity={key: found.get(key) for key in
                              ("state", "rule", "eligible", "note", "basis_status", "declaration_source",
                               "rationale", "reason", "observable_component", "expected_evidence")
                              if key in found},
                 rules=list(OPPORTUNITY_RULES))


# == link 5 · the Management Trace evidence ========================================================================
def evidence_link(trace: Mapping | None, competency_code: str, *, record: Mapping | None = None,
                  framing: Mapping | None = None) -> dict:
    """What the record of one encounter supports, behavior by behavior. A reading, never an assessment."""
    if trace is None:
        return _link(EVIDENCE, MISSING, why="No record was named, so no evidence was read.")
    reading = cb.read(dict(trace), str(competency_code), record=record, framing=framing)
    observed = reading["states"].get(cb.OBSERVED, 0)
    return _link(EVIDENCE, PRESENT if observed else MISSING,
                 why=(f"The record carries the resident's own evidence of {observed} of "
                      f"{len(reading['behaviors'])} behaviors."
                      if observed else
                      "The record carries no evidence of any of this competency's behaviors; each one says why."),
                 reading=reading)


# == link 6 · the formative feedback ===============================================================================
#: What a formative note may be made of, state by state. ONE sentence per state, composed over the behavior's own
#: words and the record's own fields -- not written for the occasion and not produced by any model. The feedback
#: never addresses the resident in the second person and never names what they should have done: it says what the
#: record carries and where, which is the only thing a record can say.
FEEDBACK_SENTENCES = {
    cb.OBSERVED: ("The record of this encounter carries the resident's own words for «{behavior}», in {where}. "
                  "What a person reads is the quoted evidence beside this line."),
    cb.NOT_OBSERVED_WITH_OPPORTUNITY: ("This encounter offered the opportunity to show «{behavior}» ({rule}), and "
                                       "the fields where its evidence would be ({where}) carry nothing. An absence "
                                       "of evidence in a record is not a demonstrated absence of anything."),
    cb.NOT_ASSESSABLE: ("«{behavior}» cannot be observed in this encounter: {why} Nothing follows from this line "
                        "about the person."),
    cb.INSUFFICIENT: ("The record does not establish anything about «{behavior}»: {why} It is an absence of "
                      "information, not an observation."),
}

#: What a formative reading of this kind may never contain: the repository's own list, plus the words that would
#: turn a reading into a verdict. ``feedback_problems`` measures it over the composed text.
FORBIDDEN_CLAIMS = tuple(sorted(set(
    ct.FORBIDDEN_MODEL_CLAIMS
    + ("you should", "well done", "poorly", "excellent", "adequate performance", "deficien", "ranked",
       "pass/fail", "out of 5", "level 1", "level 2", "level 3", "level 4", "level 5"))))

#: What the feedback is, in every structure that names it. There is no second state.
PROPOSED = cb.PROPOSED

#: Why a formative reading reaches nobody today. Read from the registry, never asserted here.
NOT_SHOWN = ("No faculty decision has approved any framework as a formative reading framework, so this reading is "
             "built, inspected and shown to nobody. It is decision E-C1 of the consolidated pending register.")


def _where(paths: Sequence[str]) -> str:
    return ", ".join(f"«{path}»" for path in paths) or "no field of the record"


def formative_feedback(reading: Mapping, *, program: Mapping | None = None) -> dict:
    """The sixth link: formative feedback GROUNDED IN EVIDENCE, composed and never written.

    One line per observable behavior, each one made of the declared sentence for its state, the behavior's own
    words, the fields the binding names and -- when there is evidence -- that evidence quoted from the record.
    There is no total, no count that adds up to anything and no sentence about the person.
    """
    reading = dict(reading or {})
    program = dict(program or {})
    lines = []
    for item in reading.get("behaviors") or ():
        state = str(item.get("state"))
        template = FEEDBACK_SENTENCES.get(state)
        if template is None:
            raise ChainError(f"{item.get('behavior_id')}: {state!r} is not one of the four states")
        rule = str(dict(item.get("opportunity") or {}).get("rule") or "no declared rule")
        text = template.format(behavior=str(item.get("behavior") or ""),
                               where=_where(list(item.get("reads") or ())),
                               rule=rule, why=str(item.get("why") or ""))
        lines.append({
            "behavior_id": item.get("behavior_id"), "behavior": item.get("behavior"),
            "state": state, "state_meaning": cb.STATE_MEANING.get(state),
            "note": text,
            "composed_from": {"sentence": state, "fields": list(item.get("reads") or ()),
                              "words_of_the_behavior": "verbatim from the competency's observable behavior"},
            # the evidence a person reads BESIDE the line, quoted from the record with its step and its field
            # quoted from the record: the step, the FIELD PATH the curricular layer read it at, the words and
            # their provenance. ``own_words`` is carried when the record distinguishes the resident's own phrasing
            # from the application's (``curricular_view._mark``), because a composed phrase is not their sentence.
            "evidence": [{"step": found.get("step"), "field": found.get("path"),
                          "value": found.get("value"), "provenance": found.get("provenance"),
                          **({"how": found["how"]} if found.get("how") is not None else {}),
                          **({"own_words": found["own_words"]} if found.get("own_words") is not None else {})}
                         for found in (item.get("evidence") or ())],
            "declared_gap": item.get("declared_gap"),
        })
    return {
        "schema": "curricular_formative_feedback_v1", "version": VERSION,
        "challenge_id": reading.get("challenge_id"), "trace_digest": reading.get("trace_digest"),
        "lines": lines,
        "phrase_book": {state: FEEDBACK_SENTENCES[state] for state in sorted(FEEDBACK_SENTENCES)},
        "model_calls": 0,
        "states": dict(reading.get("states") or {}),
        "reflection_is_a_separate_source": reading.get("reflection"),
        # the two questions that are not the same question, answered from the registry and not asserted here
        "may_be_shown": bool(program) and cr.may_be_read_formatively(program),
        "why_not_shown": None if (program and cr.may_be_read_formatively(program)) else NOT_SHOWN,
        "approval": NOT_APPROVED, "state": PROPOSED,
        "what_this_is_not": ("A score, a level, a judgment of competence or a message to the resident. Each line "
                            "says what the record carries and where, the states do not add up to anything, and a "
                            "person reads them with the quoted evidence beside each one."),
    }


def feedback_problems(feedback: Mapping) -> list:
    """Every forbidden claim in the composed feedback. Empty is good, and a test asks for empty."""
    problems = []
    for line in dict(feedback or {}).get("lines") or ():
        said = str(line.get("note") or "").lower()
        for word in FORBIDDEN_CLAIMS:
            if word in said:
                problems.append({"behavior_id": line.get("behavior_id"), "forbidden": word,
                                 "note": line.get("note")})
    return problems


# == the chain =====================================================================================================
def chain(program: Mapping, competency_code: str, *, trace: Mapping | None = None,
          record: Mapping | None = None, framing: Mapping | None = None) -> dict:
    """The six links end to end for one competency, each with its own state. Nothing missing is invented.

    The chain stops reporting a link as resolved the moment one before it is refused: a reading built on an
    unverified document is not a reading, and this says so rather than producing one anyway.
    """
    program = dict(program or {})
    links = [document_link(program), competency_link(program, competency_code),
             behavior_link(program, competency_code)]
    if links[0]["state"] == REFUSED:
        # the guard of the first link decides the rest: an unverified document may not read any encounter, so the
        # three links that would read one are declared refused BY IT and not evaluated behind its back
        for name in (OPPORTUNITY, EVIDENCE, FEEDBACK):
            links.append(_link(name, REFUSED,
                               why=(f"{program.get('program_id')}'s document is not verified, and this repository "
                                    f"refuses to read a real encounter with an unverified curriculum."),
                               refused_by=DOCUMENT))
    else:
        links.append(opportunity_link(competency_code, record=record))
        links.append(evidence_link(trace, competency_code, record=record, framing=framing))
        reading = dict(links[-1].get("reading") or {})
        if reading:
            feedback = formative_feedback(reading, program=program)
            problems = feedback_problems(feedback)
            if problems:
                raise ChainError(f"the composed feedback carries forbidden claims: {problems}")
            # When the ENCOUNTER offered no opportunity, evidence the record happens to carry is INCIDENTAL
            # (decision D-6: an encounter generated for one challenge can offer others). The repository's reading
            # layer reports it, and so does this -- with the refusal beside it, never instead of it and never
            # silently dropped.
            incidental = links[-2]["state"] == REFUSED
            links.append(_link(FEEDBACK, PRESENT,
                               why=("Composed from the record's own evidence, with the declared sentence of each "
                                    "state. Shown to nobody: no framework is approved."),
                               feedback=feedback, shown_to_anybody=False,
                               evidence_is_incidental=incidental,
                               incidental_note=(None if not incidental else
                                                "This encounter offered no declared opportunity for this "
                                                "competency, so whatever the record carries for it is an "
                                                "incidental observation (D-6) and not what the encounter was "
                                                "built to show.")))
        else:
            links.append(_link(FEEDBACK, MISSING,
                               why="No evidence was read, so there is nothing to compose a formative note from."))
    by_name = {item["link"]: item for item in links}
    broken = [name for name in LINKS if by_name[name]["state"] != PRESENT]
    return {
        "schema": "curricular_chain_v1", "version": VERSION,
        "program_id": program.get("program_id"), "competency": str(competency_code),
        "links": links, "by_link": {name: by_name[name]["state"] for name in LINKS},
        "complete": not broken,
        "first_link_not_resolved": broken[0] if broken else None,
        "approval": NOT_APPROVED,
        "what_this_is_not": ("An assessment, an approval or a reading anybody is shown. It is the six links of the "
                            "curricular architecture with each one's state, and a link nobody has supplied stays "
                            "missing."),
    }


# == the training-level axis, which is TWO axes ====================================================================
#: The two different things a "level" can mean here, and they are not the same question (``curriculum``'s own
#: words: "ACGME milestone levels and Royal College stages are not PGY years").
TRAINING_YEAR = "TRAINING_YEAR_OF_THE_RESIDENCY_THIS_REPOSITORY_ASSIGNS"
DOCUMENT_LEVEL = "THE_LEVEL_OR_STAGE_THE_OFFICIAL_DOCUMENT_DESCRIBES"
LEVEL_AXES = (TRAINING_YEAR, DOCUMENT_LEVEL)

LEVEL_AXIS_MEANING = {
    TRAINING_YEAR: ("The year of training this repository assigns a competency to, read from ``curriculum`` and "
                    "decided by this programme. It selects what a resident of that year may be placed in."),
    DOCUMENT_LEVEL: ("The level or stage the official document itself describes for the element the mapping cites "
                     "(``level_described``, ``stage``). It is a property of the DOCUMENT, it is never assigned to "
                     "anybody here, and every mapping that carries one also carries «no level is assigned»."),
}


def level_axis(program: Mapping) -> dict:
    """Both level axes of one programme, measured: what it binds by training year and what its document describes.

    An adaptability test binds neither, and that is not an oversight to fill in from memory: the level scale of a
    milestones document is read off the document (``verification.V3_LEVEL_SCALE``), like its page convention.
    """
    program = dict(program or {})
    years: dict = {}
    described: dict = {}
    with_a_level: list = []
    for item in program.get("competencies") or ():
        years.setdefault(item.get("training_year"), []).append(item["code"])
        if cr.may_read_evidence(program):
            import competency_mapping
            mapping = competency_mapping.mapping_for_challenge(str(item["code"]))
            found = False
            for cited in mapping.get("competency_mapping") or ():
                level = cited.get("level_described") or cited.get("stage")
                if level is not None:
                    described.setdefault(str(level), []).append(f"{item['code']}·{cited.get('code')}")
                    found = True
            if found:
                with_a_level.append(str(item["code"]))
    return {
        "schema": "curricular_level_axes_v1", "program_id": program.get("program_id"),
        "axes": list(LEVEL_AXES), "meaning": dict(LEVEL_AXIS_MEANING),
        TRAINING_YEAR: {"levels": sorted((key for key in years if key is not None)),
                        "unassigned": sorted(years.get(None) or ()),
                        "by_level": {key: sorted(value) for key, value in sorted(
                            years.items(), key=lambda pair: (pair[0] is None, pair[0]))},
                        "selects_with": "curricular_registry.select(program, level=...)"},
        DOCUMENT_LEVEL: {"levels": sorted(described),
                         "by_level": {key: sorted(value) for key, value in sorted(described.items())},
                         # WHICH competencies record one, which is not the same as how many levels appear: a
                         # mapping may cite an element without saying which level of the milestone describes it,
                         # and then this axis has nothing for that competency.
                         "competencies_with_a_level": sorted(with_a_level),
                         "competencies_without_a_level": sorted(
                             str(item["code"]) for item in program.get("competencies") or ()
                             if str(item["code"]) not in with_a_level),
                         "read_from": ("competency_mapping.CHALLENGE_MAPPINGS[*].level_described / .stage, which "
                                       "exists only for a document somebody verified"),
                         "assigned_to_anybody": False},
        "they_are_not_the_same": ("curriculum.py says it in its own first lines: «ACGME milestone levels and Royal "
                                  "College stages are not PGY years». One selects what a resident of a year may be "
                                  "placed in; the other says which level of the milestone the cited element "
                                  "belongs to. Neither is assigned to a person by this software."),
        "approval": NOT_APPROVED,
    }
