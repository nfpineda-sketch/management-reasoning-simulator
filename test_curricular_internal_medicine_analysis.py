"""FD-IM2: how far the Internal / Hospital Medicine framework can go WITHOUT the document nobody has verified.

WHERE THIS STARTS. ``curricular_registry`` declares two programmes. Emergency Medicine is the reference, assembled
from the three official documents this repository verified. Internal / Hospital Medicine is the adaptability test:
its official document has **not been obtained or verified**, so its programme is
``PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM`` and may not read any real encounter's evidence. That line is
correct and this module does not move it: nothing here declares a competency, verifies a document, or lifts a
provisional state.

WHAT IT ADDS, and it is three measurements and no curriculum:

1 · **What exactly is missing**, measured with this repository's own validator rather than asserted. Every
    candidate document of ``docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md`` is pushed through
    ``curricular_program.declare_document`` with exactly what the published collection knows about it, and the
    refusal it comes back with IS the list of missing fields. Each missing field is then attributed to who can
    supply it -- a machine, a person holding the document, or a faculty decision -- and the answer today is that
    **no field of any candidate can be supplied by a machine**.

2 · **The structure, completed to the record side only.** The reverse mapping of FD-IM-02 starts from what the
    simulator can record and leaves the competency column empty on purpose. That table is turned into a derived,
    checkable structure: one slot per field of the record that the SHARED lexicon
    (``curricular_behaviors.BEHAVIOR_LEXICON``) can bind, each validated against a real field of a trace step,
    each marked as conduct or as context, and each carrying **no competency at all** -- a declared gap whose
    pending source is one of the five candidate documents, unassigned. The competency side stays at zero
    because every document this repository has verified is an Emergency Medicine document, measured from
    ``competency_mapping.SOURCES``, and a competency that could only be declared by citing an unverified document
    is named as a gap instead of declared.

3 · **What a specialty costs**, measured on a probe rather than claimed from memory, in both directions: a third
    specialty declared through the same path is refused while it says nothing about verification, and the same
    declaration with a signed and dated verification reads. One declaration, no module of the simulator changed.

WHAT IT NEVER DOES. It approves nothing, promotes nothing, writes no curricular content of Internal or Hospital
Medicine, opens no document, reaches no network, calls no model, and scores, ranks or judges nothing.
"""
from __future__ import annotations

import pathlib
import re
from typing import Any, Mapping

import curricular_behaviors as cb
import curricular_program as cp
import curricular_registry as cr
import curricular_sources as cs
import curricular_view as cv

ROOT = pathlib.Path(__file__).resolve().parent

#: The published collection is the ONE place the candidate documents live. They are read from it rather than
#: copied here, so this module cannot drift from the document a person will be reading, and a change to that
#: table's shape fails loudly in a test instead of silently producing a shorter list.
COLLECTION_DOC = "docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md"

#: The specialty key as this repository named it while the two specialties shared one declaration. SUPERSEDED on
#: 2026-12-22 by the two keys below (FD-CURR4-02, ``TD-252``); kept because the superseded declaration still carries
#: it. It is the one field of a document declaration that is the repository's own and not the document's.
SPECIALTY = "internal_hospital_medicine"
INTERNAL_MEDICINE_SPECIALTY = "internal_medicine"
HOSPITAL_MEDICINE_SPECIALTY = "hospital_medicine"

#: How a candidate document is attributed to one of the two specialties: by the ORGANIZATION and the TITLE the
#: published collection already records, never by reading the document, which nobody has done. Declared here,
#: beside the candidates, and reused by whoever needs the partition.
HOSPITAL_MEDICINE_MARKERS = ("hospital medicine", "society of hospital medicine")
INTERNAL_MEDICINE_MARKERS = ("internal medicine",)
UNATTRIBUTED = "unattributed"


def specialty_of_candidate(candidate) -> str:
    """Which of the two specialties this candidate belongs to, from its organization and its title alone."""
    said = f"{dict(candidate).get('organization') or ''} {dict(candidate).get('document') or ''}".lower()
    if any(marker in said for marker in HOSPITAL_MEDICINE_MARKERS):
        return HOSPITAL_MEDICINE_SPECIALTY
    if any(marker in said for marker in INTERNAL_MEDICINE_MARKERS):
        return INTERNAL_MEDICINE_SPECIALTY
    return UNATTRIBUTED

#: Until a faculty decision says otherwise. It travels with everything this module returns.
NOT_APPROVED = cs.NOT_APPROVED

#: Who can supply each field a document declaration requires (``curricular_program.DOCUMENT_FIELDS``). These are
#: not degrees of one scale: they are three different kinds of work, and only the first needs nobody.
BY_A_MACHINE = "A_MACHINE_CAN_SUPPLY_IT_FROM_WHAT_THIS_REPOSITORY_ALREADY_HOLDS"
BY_A_PERSON_WITH_THE_DOCUMENT = "ONLY_A_PERSON_HOLDING_THE_DOCUMENT_CAN_SUPPLY_IT"
BY_A_FACULTY_DECISION = "ONLY_A_FACULTY_OR_PROGRAMME_DECISION_CAN_SUPPLY_IT"

FIELD_SUPPLIER: dict = {
    # the specialty is this repository's own key for the programme, and nothing else
    "specialty": BY_A_MACHINE,
    # these three are in the published collection, taken from the organizations' public pages -- which is NOT the
    # document. A machine can carry them; it cannot confirm them, and the collection says so for each one.
    "organization": BY_A_PERSON_WITH_THE_DOCUMENT,
    "document": BY_A_PERSON_WITH_THE_DOCUMENT,
    "url": BY_A_PERSON_WITH_THE_DOCUMENT,
    # the Royal College's own policy puts the version code and the date ON THE COVER PAGE: the file name is not
    # the version, and the collection records that trap. Reading a cover page is holding the document.
    "version": BY_A_PERSON_WITH_THE_DOCUMENT,
    # this repository requires a page convention for every source, and it can only be read off the PDF
    "page_convention": BY_A_PERSON_WITH_THE_DOCUMENT,
    # and a verification nobody signed and dated is not a verification -- already enforced, not asserted here
    "verified_on": BY_A_PERSON_WITH_THE_DOCUMENT,
    "verified_by": BY_A_PERSON_WITH_THE_DOCUMENT,
}

#: What the record slots are waiting for. A slot with no competency is a GAP, and its pending source is the
#: document nobody has chosen yet -- never one of the five, because choosing is not a measurement.
AWAITING = "AWAITING_A_COMPETENCY_FROM_A_VERIFIED_DOCUMENT"
PENDING_SOURCE = ("The official Internal / Hospital Medicine document, not yet obtained or verified. Which of the "
                  "candidates of " + COLLECTION_DOC + " is THE document is a programme decision, not a "
                  "measurement, and this module does not take it.")


class InternalMedicineError(ValueError):
    """A measurement this module cannot make as declared."""


# -- 1 · the candidate documents, and what each one is missing ------------------------------------------------------
def _collection_text() -> str:
    path = ROOT / COLLECTION_DOC
    if not path.is_file():
        raise InternalMedicineError(f"{COLLECTION_DOC} is the one place the candidate documents live, and it is "
                                    f"not there")
    return path.read_text(encoding="utf-8")


def _cells(line: str) -> list | None:
    """The cells of a numbered row of the collection's candidate table, or None for any other line."""
    found = re.match(r"^\|\s*(\d+)\s*\|(.+)\|\s*$", line)
    if not found:
        return None
    return [found.group(1)] + [cell.strip() for cell in found.group(2).split("|")]


def _plain(cell: str) -> str:
    """One cell as a declaration would carry it: without the document's own emphasis or code ticks."""
    return re.sub(r"\s+", " ", str(cell).replace("**", "").replace("`", "").replace("*", "")).strip()


def candidates() -> list:
    """The five candidate documents, read from the published collection. None of them is a source.

    What is carried is what the collection carries: the organization, the document's title, the version **as the
    public source states it** and the link. Every one of them is ``NOT_VERIFIED`` and may not read a real
    encounter's evidence, and that is not a property of this list -- it is what the document state means.
    """
    found = []
    for line in _collection_text().splitlines():
        cells = _cells(line)
        if cells is None or len(cells) < 5:
            continue
        found.append({
            "n": int(cells[0]),
            "organization": _plain(cells[1]),
            "document": _plain(cells[2]),
            "version_as_the_public_source_states_it": _plain(cells[3]),
            # and the one a declaration would need, which is NOT the same thing: the Royal College's policy puts
            # the version code and the date ON THE COVER PAGE, and ACGME's international edition carries a
            # different date. Nobody has read a cover page, so this is None -- declared, not absent by omission.
            "version_from_the_cover_page": None,
            "url": _plain(cells[4]),
            # 2026-12-22: the specialty of the candidate's OWN programme, attributed from its organization and
            # title (FD-CURR4-02). Until the split every candidate carried the combined key, so the state of one
            # verification would have applied to both specialties at once.
            "specialty": specialty_of_candidate({"organization": _plain(cells[1]), "document": _plain(cells[2])}),
            "specialty_key_before_the_split": SPECIALTY,
            "document_state": cp.NOT_VERIFIED,
            "may_read_evidence": cp.may_read_evidence(cp.NOT_VERIFIED),
            "nobody_opened_it": True,
            "what_this_is_not": ("A source. It was collected from the organizations' public pages; nobody has "
                                 "opened it for this project, so it locates no competency and carries no page "
                                 "convention."),
        })
    if not found:
        raise InternalMedicineError(f"{COLLECTION_DOC} no longer presents its candidate documents as a numbered "
                                    f"table: the candidates cannot be read, and they are not guessed")
    return found


def missing_fields(candidate: Mapping) -> list:
    """What this candidate is missing, MEASURED by the declaration validator itself.

    The candidate is pushed through ``curricular_program.declare_document`` with exactly what the collection knows,
    and the ``ProgramError`` it raises is parsed back into the field names. Nothing is listed from memory: if the
    required fields ever change, this answer changes with them, and if a candidate ever becomes declarable the
    list comes back empty -- which is itself the measurement.
    """
    candidate = dict(candidate or {})
    known = {"organization": candidate.get("organization"), "document": candidate.get("document"),
             "version": candidate.get("version_as_the_public_source_states_it"), "url": candidate.get("url"),
             "specialty": candidate.get("specialty") or specialty_of_candidate(candidate)}
    try:
        cp.declare_document(**known)
    except cp.ProgramError as refused:
        # only the list the refusal NAMES, never every field whose word happens to appear in the sentence: the
        # refusal reads "a curricular document needs ...", and matching the whole string reported ``document``
        # as missing for all five candidates although every one of them carries a title.
        said = str(refused)
        if "needs" not in said:
            raise InternalMedicineError(f"declare_document refused without naming the fields: {said!r}")
        named = [part.strip() for part in said.split("needs", 1)[1].split(",")]
        missing = [name for name in cp.DOCUMENT_FIELDS if name in named]
        if len(missing) != len(named):
            raise InternalMedicineError(f"declare_document named a field this module does not know: {said!r}")
        return missing
    return []


def document_readiness() -> dict:
    """Per candidate: what is known, what is missing (measured) and who can supply each missing field.

    The number that matters is the last one: how many of the missing fields a machine could supply. Today it is
    zero, for every candidate, and that is why this line stops where it stops.
    """
    found = []
    for candidate in candidates():
        missing = missing_fields(candidate)
        found.append({
            "n": candidate["n"], "organization": candidate["organization"], "document": candidate["document"],
            "known_from_the_public_page": sorted(name for name in ("organization", "document", "url", "specialty")
                                                 if candidate.get(name)),
            "missing": missing,
            "who_can_supply_each": {name: FIELD_SUPPLIER[name] for name in missing},
            "a_machine_could_supply": [name for name in missing if FIELD_SUPPLIER[name] == BY_A_MACHINE],
            "document_state": candidate["document_state"],
            "may_read_evidence": candidate["may_read_evidence"],
        })
    return {
        "schema": "im_document_readiness_v1",
        "measured_with": "curricular_program.declare_document",
        "required_fields": list(cp.DOCUMENT_FIELDS),
        "candidates": found,
        "candidates_declared": len(found),
        "candidates_that_could_be_declared_today": len([item for item in found if not item["missing"]]),
        "fields_a_machine_could_supply": sorted({name for item in found for name in item["a_machine_could_supply"]}),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("A verification. It measures what a declaration would refuse today and who would have "
                            "to supply each missing field; it opens no document and chooses none."),
    }


# -- 2 · the structure, completed to the record side only -----------------------------------------------------------
def record_slots() -> list:
    """One slot per field of the record that the SHARED lexicon can bind, derived and never hand-written.

    Derived from ``curricular_behaviors.BEHAVIOR_LEXICON``: the same table that binds Emergency Medicine's
    behaviors, so a specialty added later binds through it too and no second lexicon appears. Each slot is
    validated against a real field of a trace step (``curricular_view.STEP_PATHS``) and marked as conduct or as
    context -- a slot that reads only context can carry what the encounter PUT IN FRONT of the resident, never
    evidence of the resident's own conduct, and the two are not interchangeable.
    """
    gathered: dict = {}
    for phrases, paths in cb.BEHAVIOR_LEXICON:
        for path in paths:
            gathered.setdefault(str(path), set()).update(str(phrase) for phrase in phrases)
    found = []
    for path in sorted(gathered):
        if path not in cv.STEP_PATHS:
            raise InternalMedicineError(f"{path!r} is in the lexicon and is not a field of a trace step: the "
                                        f"structure is derived from the record, and this slot has no record")
        found.append({
            "records_in": path,
            "is_context_not_conduct": cb._is_context(path),
            "lexicon_phrases": sorted(gathered[path]),
            # the competency column of FD-IM-02's reverse mapping, and it stays empty
            "competency": None, "locator": None,
            "state": AWAITING, "pending_source": PENDING_SOURCE,
        })
    return found


def published_table_slots() -> list:
    """The record fields the published reverse-mapping table (FD-IM-02 §3) names, read from the document itself."""
    text = _collection_text()
    section = text.split("## 3. Propuesta de mapeo")[-1].split("## 4.")[0]
    found = []
    for line in section.splitlines():
        if not line.startswith("|") or "---" in line or "simulador registra" in line:
            continue
        first = line.strip("|").split("|")[0]
        found += [token for token in re.findall(r"`([^`]+)`", first) if token not in found]
    return found


def slot_delta() -> dict:
    """What the published reverse-mapping table omits of the record, and what it names that the record has not.

    This is the finding a person filling that table needs before they fill it: the table was written with six rows
    and the shared lexicon binds more fields than that, so filling it as published would under-declare what this
    simulator can already carry.
    """
    derived = [item["records_in"] for item in record_slots()]
    published = published_table_slots()
    return {
        "schema": "im_slot_delta_v1",
        "derived_from_the_shared_lexicon": derived,
        "named_in_the_published_table": published,
        "in_the_record_and_not_in_the_table": [path for path in derived if path not in published],
        "in_the_table_and_not_in_the_lexicon": [path for path in published if path not in derived],
        "source": COLLECTION_DOC + " §3",
        "what_this_is_not": ("A correction of that table. It measures the difference so that whoever fills it in "
                            "does so against the record as it is today, and takes no decision about its rows."),
    }


def competencies_declarable_today() -> dict:
    """How many Internal / Hospital Medicine competencies can be declared by citing a VERIFIED document: measured.

    Read from ``competency_mapping.SOURCES``, which is the repository's own table of verified documents. Every
    document in it is an Emergency Medicine document, so the answer for this specialty is zero -- and a competency
    that could only be declared by citing one of the five unverified candidates is a GAP, not a competency.
    """
    import competency_mapping
    verified = []
    for name, source in competency_mapping.SOURCES.items():
        said = dict(source)
        verified.append({"name": name, "organization": said.get("organization"), "document": said.get("document"),
                         "verified_on": said.get("verified_on"),
                         # the specialty a verified document belongs to, as its own title states it
                         "is_internal_or_hospital_medicine":
                             bool(re.search(r"internal medicine|hospital medicine",
                                            str(said.get("document") or ""), re.IGNORECASE))})
    usable = [item for item in verified if item["is_internal_or_hospital_medicine"]]
    return {
        "schema": "im_declarable_competencies_v1",
        "verified_documents_of_this_repository": verified,
        "verified_documents_of_this_specialty": usable,
        "competencies_declarable_today": 0 if not usable else None,
        "why": ("Every document this repository has verified is an Emergency Medicine document. No competency of "
                "Internal or Hospital Medicine can be declared without citing a document nobody verified, so none "
                "is declared and each one is named as a gap with its pending source."),
        "approval": NOT_APPROVED,
    }


def structure(program: Mapping | None = None) -> dict:
    """The framework's structure as far as the verified sources allow: the record side, and gaps for the rest.

    2026-12-22 (FD-CURR4-02): the combined declaration was split in two, so the programme is a PARAMETER and
    defaults to the Internal Medicine successor -- the specialty whose documents the faculty commission prioritizes.
    Passing ``cr.hospital_medicine()`` measures the other one, by the same code and with no second structure.
    """
    slots = record_slots()
    declarable = competencies_declarable_today()
    program = dict(program or cr.internal_medicine())
    return {
        "schema": "im_structure_v1",
        "program_id": program.get("program_id"),
        "document_state": program["document_state"],
        "may_read_evidence": cr.may_read_evidence(program),
        # the record side, complete and derived
        "record_slots": slots,
        "conduct_slots": [item["records_in"] for item in slots if not item["is_context_not_conduct"]],
        "context_slots": [item["records_in"] for item in slots if item["is_context_not_conduct"]],
        # the competency side, deliberately empty
        "competencies_declared_by_this_line": 0,
        "competencies_declarable_today": declarable,
        "gaps": gaps(),
        # what the programme carries today, named for what it is
        "programme_as_declared_today": {
            "competencies": len(program["competencies"]),
            "behaviors": program["behaviors"], "bound": program["bound"],
            "counts_are_of": cr.COUNTS_OF_A_SAMPLE,
            "training_levels": program["training_levels"],
        },
        "approval": NOT_APPROVED,
        "what_this_is_not": ("A curriculum. No competency of Internal or Hospital Medicine is declared here, no "
                            "behavior text is written, and every slot of the record is a gap until a verified "
                            "document fills it."),
    }


def gaps() -> list:
    """The gap table: everything this framework is missing, each with its pending source. One row per gap."""
    found = [{"gap": "THE_OFFICIAL_DOCUMENT", "what_is_missing": "The document itself, chosen and verified.",
              "pending_source": PENDING_SOURCE,
              "who_can_close_it": BY_A_PERSON_WITH_THE_DOCUMENT}]
    for item in record_slots():
        found.append({
            "gap": f"COMPETENCY_FOR::{item['records_in']}",
            "what_is_missing": ("The competency and the observable behavior, in the document's own words, that "
                                "this field of the record would carry evidence for"
                                + (" -- as CONTEXT the encounter supplied, never as the resident's conduct."
                                   if item["is_context_not_conduct"] else ".")),
            "pending_source": item["pending_source"],
            "who_can_close_it": BY_A_PERSON_WITH_THE_DOCUMENT,
        })
    found.append({"gap": "THE_TRAINING_LEVELS",
                  "what_is_missing": ("Which training level each competency belongs to. Emergency Medicine takes "
                                      "its levels from the curriculum's own ``year``; this specialty has no "
                                      "document to take them from, so it declares none."),
                  "pending_source": PENDING_SOURCE, "who_can_close_it": BY_A_PERSON_WITH_THE_DOCUMENT})
    # and the two gap classes this repository has already measured for ANY specialty, carried rather than restated
    for name, why in cs.KNOWN_GAPS.items():
        found.append({"gap": f"SHARED::{name}", "what_is_missing": why,
                      "pending_source": "Not this document: a decision about what the record carries.",
                      "who_can_close_it": BY_A_FACULTY_DECISION})
    return found


# -- 3 · what is missing before the programme stops being provisional -----------------------------------------------
#: Each condition: what it is, who can satisfy it, and the check that MEASURES whether it is satisfied today.
#: ``FOLLOWS`` is not work: it is the declaration that can only honestly be written once the rest hold.
FOLLOWS = "IT_IS_A_DECLARATION_THAT_FOLLOWS_FROM_THE_OTHERS_AND_IS_NOT_WORK_OF_ITS_OWN"

CONDITIONS: tuple = (
    {"id": "C1_A_DOCUMENT_IS_CHOSEN", "who": BY_A_FACULTY_DECISION,
     "what": "One document is chosen as THE official document of this specialty, out of the collected candidates.",
     "measured_by": "curricular_registry.internal_medicine() / hospital_medicine() ['documents']"},
    {"id": "C2_THE_COVER_PAGE_IS_READ", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": ("Organization, title and version are read from the document itself. The collection records that the "
              "Royal College puts the version code and the date on the cover page, and that ACGME's international "
              "edition carries a different date: neither is settled by a file name."),
     "measured_by": "curricular_program.declare_document (version)"},
    {"id": "C3_THE_PAGE_CONVENTION_IS_RECORDED", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": "The page convention this repository requires of every source, read off the document.",
     "measured_by": "curricular_program.declare_document (page_convention)"},
    {"id": "C4_THE_VERIFICATION_IS_SIGNED_AND_DATED", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": ("Who verified it and when. A claim of verification without both is refused, so this is not a "
              "formality: it is the only thing that lets a framework read a real encounter's evidence."),
     "measured_by": "curricular_sources._document_state"},
    {"id": "C5_AT_LEAST_ONE_COMPETENCY_IS_LOCATED", "who": BY_A_PERSON_WITH_THE_DOCUMENT,
     "what": ("A competency with its code, its label, where it is in the document and at least one observable "
              "behavior in the document's own words. A competency with no observable behavior is refused."),
     "measured_by": "curricular_program.declare_competency"},
    {"id": "C6_THE_DOCUMENT_STATE_IS_DECLARED_VERIFIED", "who": FOLLOWS,
     "what": ("The declaration carries VERIFIED -- which C4 makes impossible to write without a signature "
              "and a date."),
     "measured_by": "curricular_program.may_read_evidence"},
    {"id": "C7_THE_BEHAVIORS_BIND_OR_BECOME_DECLARED_GAPS", "who": BY_A_MACHINE,
     "what": ("Each behavior is bound to the fields of the record through the shared lexicon, and the ones nothing "
              "binds become declared gaps. This is the only condition a machine can satisfy, and it needs nothing "
              "built: the path already exists and this line measured it on the record side."),
     "measured_by": "curricular_behaviors.match / curricular_program.build"},
    {"id": "C8_A_FACULTY_DECISION_APPROVES_A_READING", "who": BY_A_FACULTY_DECISION,
     "what": ("Whether the framework may be READ beside an encounter, and -- a separate decision that does not "
              "follow from it -- whether it may take part in deciding a competence. Neither is needed to stop "
              "being provisional; both are needed before any reading is shown to anyone."),
     "measured_by": "curricular_registry.may_be_read_formatively / may_assess_competence"},
)


def _satisfied(condition: Mapping, program: Mapping | None = None) -> bool:
    """Whether this condition holds TODAY, each one measured on the live declarations and never asserted."""
    program = dict(program or cr.internal_medicine())
    identifier = str(dict(condition).get("id"))
    if identifier == "C1_A_DOCUMENT_IS_CHOSEN":
        return bool(program.get("documents"))
    if identifier == "C2_THE_COVER_PAGE_IS_READ":
        # measured on the declared field, because the VALIDATOR cannot measure it: ``declare_document`` only asks
        # that ``version`` be a non-empty string, and a version copied from an organization's public page is one.
        return any(str(item.get("version_from_the_cover_page") or "").strip() for item in candidates())
    if identifier == "C3_THE_PAGE_CONVENTION_IS_RECORDED":
        return not any("page_convention" in missing_fields(item) for item in candidates())
    if identifier == "C4_THE_VERIFICATION_IS_SIGNED_AND_DATED":
        said = dict(program.get("document") or {})
        return all(str(said.get(name) or "").strip() not in ("", "not verified")
                   and "nobody" not in str(said.get(name) or "") for name in ("verified_on", "verified_by"))
    if identifier == "C5_AT_LEAST_ONE_COMPETENCY_IS_LOCATED":
        return any(str(item.get("locator") or "").strip() and "adaptability test" not in str(item.get("locator"))
                   for item in program.get("competencies") or ())
    if identifier == "C6_THE_DOCUMENT_STATE_IS_DECLARED_VERIFIED":
        return cr.may_read_evidence(program)
    if identifier == "C7_THE_BEHAVIORS_BIND_OR_BECOME_DECLARED_GAPS":
        # the path exists and works: every record slot of the structure binds through the shared lexicon
        return bool(record_slots())
    if identifier == "C8_A_FACULTY_DECISION_APPROVES_A_READING":
        return cr.may_be_read_formatively(program)
    raise InternalMedicineError(f"{identifier!r} has no measurement")


def provisional_until(program: Mapping | None = None) -> dict:
    """Every condition, with whether it holds today and who can make it hold. Nothing here is satisfiable by code.

    One programme at a time since the split (FD-CURR4-02): verifying one specialty's document says nothing about
    the other's, and this is where that stops being a sentence and becomes two separate answers.
    """
    program = dict(program or cr.internal_medicine())
    found = [{**dict(condition), "satisfied_today": _satisfied(condition, program)} for condition in CONDITIONS]
    blocking = [item for item in found if not item["satisfied_today"]]
    return {
        "schema": "im_provisional_until_v1",
        "program_id": program.get("program_id"),
        "document_state_today": program["document_state"],
        "conditions": found,
        "blocking": [item["id"] for item in blocking],
        "blocking_that_a_machine_could_close": [item["id"] for item in blocking if item["who"] == BY_A_MACHINE],
        "by_who": {name: [item["id"] for item in blocking if item["who"] == name]
                   for name in (BY_A_MACHINE, BY_A_PERSON_WITH_THE_DOCUMENT, BY_A_FACULTY_DECISION, FOLLOWS)},
        "approval": NOT_APPROVED,
        "what_this_is_not": ("A plan to lift the provisional state. It measures what is missing and who can supply "
                             "it; this line satisfies none of the conditions and lifts nothing."),
    }


# -- 4 · what a specialty costs, measured in both directions --------------------------------------------------------
#: The probe is a declaration and never a curriculum: its words are its own, it names no organization's document,
#: and it exists for exactly as long as the measurement.
PROBE_SPECIALTY = "adaptability_probe_not_a_curriculum"


def third_specialty_probe(*, verified: bool = False) -> dict:
    """Declare a THIRD specialty through the same path and measure what it took, in both directions.

    ``verified=False`` -- the honest default for a document nobody opened -- must be refused at the gate every
    route of this layer goes through. ``verified=True``, with the signature and the date that a verification
    requires, must read. The pair is the measurement: the refusal means something only because the same
    declaration, verified, reads.
    """
    import clinical_trace_example as example
    behavior = "Names the management priority and what they expect of it."
    competency = cp.declare_competency("PROBE-1", "A probe competency, written for this measurement",
                                       "no document: this is a probe", [{"behavior": behavior}])
    fields: dict[str, Any] = {
        "organization": "(the probe)", "document": "A probe declaration, not a document",
        "version": "0", "url": "(none: nothing was fetched)", "specialty": PROBE_SPECIALTY,
        "page_convention": "(none)",
        "verified_on": "2026-12-21" if verified else "not verified",
        "verified_by": "the probe's own declaration" if verified else "nobody: this is a probe",
    }
    document = cp.declare_document(document_state=cp.VERIFIED if verified else cp.NOT_VERIFIED, **fields)
    program = cp.build(document, [{**competency, "training_year": None}])
    framework = cp.framework_of(program)
    permitted = cs.may_read_evidence(framework)
    read, refusal = None, None
    try:
        read = cs.read(example.build()["trace"], framework)
    except cs.CurricularSourceError as refused:
        refusal = str(refused)
    return {
        "schema": "im_adaptability_probe_v1",
        "verified": bool(verified),
        "declaration_lines": 1,
        "document_state": program["document_state"],
        "bound": program["bound"], "behaviors": program["behaviors"],
        "may_read_evidence": permitted,
        "read_criteria": None if read is None else len(read["criteria"]),
        "refusal": refusal,
        "what_this_is_not": "A specialty. It is a probe, declared for this measurement and nothing else.",
    }


def adaptability_cost() -> dict:
    """What adding a specialty costs, measured here rather than remembered, and what this line changed.

    ``curricular_registry.adaptability`` already answers "one declaration". This re-measures it on a probe -- a
    third specialty, declared and read through the same four shared pieces -- and adds the part that answer was
    missing: the counts of a PROVISIONAL programme are counts of a sample, and sitting them beside the reference's
    counts without that word invites reading them as a curriculum's.
    """
    registry = cr.adaptability()
    refused, permitted = third_specialty_probe(verified=False), third_specialty_probe(verified=True)
    return {
        "schema": "im_adaptability_cost_v1",
        "as_the_registry_measures_it": registry,
        "probe_without_a_verification": refused,
        "probe_with_a_signed_and_dated_verification": permitted,
        "shared_pieces": registry["shared"],
        "what_a_third_specialty_cost": ("One declaration, measured: the same declare_document / declare_competency, "
                                        "the same lexicon, the same reading layer and the same record. No module "
                                        "of the simulator changed for it."),
        "what_this_line_added": ("One module that declares no curriculum and one test file. It added no "
                                 "competency, no behavior text, no lexicon entry and no framework, and it "
                                 "changed no physiology, no authority and no screen."),
        "the_qualifier_the_counts_need": ("A provisional programme's competency, behavior and bound counts are "
                                          "counts of a SAMPLE. Beside the reference programme's they look "
                                          "comparable, and they are not."),
        "approval": NOT_APPROVED,
    }


def report() -> dict:
    """Everything this line measured, in one place. A measurement, and no part of it approves anything."""
    return {
        "schema": "im_framework_report_v1",
        # since the split, the report answers for EACH specialty and never for both at once (FD-CURR4-02)
        "program_ids": [cr.INTERNAL_MEDICINE, cr.HOSPITAL_MEDICINE],
        "superseded_program_id": cr.INTERNAL_HOSPITAL_MEDICINE,
        "document_readiness": document_readiness(),
        "structure": structure(),
        "structure_hospital_medicine": structure(cr.hospital_medicine()),
        "slot_delta": slot_delta(),
        "provisional_until": provisional_until(),
        "provisional_until_hospital_medicine": provisional_until(cr.hospital_medicine()),
        "adaptability_cost": adaptability_cost(),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("A curriculum, a verification, an approval or a promotion. Internal / Hospital "
                             "Medicine remains provisional and may not read any real encounter's evidence."),
    }
