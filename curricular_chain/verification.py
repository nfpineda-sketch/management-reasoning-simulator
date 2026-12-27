"""FD-CURR5: the HUMAN documentary verification worksheet -- which PDF, which version, which page, which competency.

THE COMMISSION (faculty, 2026-12-22, literal): «**Prepara la verificación documental humana indicando exactamente
qué PDF, versión, página y competencia necesitamos comprobar.**»

WHAT WAS ALREADY THERE, AND WHAT WAS NOT. The previous cycle declared the six STEPS of the verification
(``test_curriculum_specialty_separation_analysis.VERIFICATION_STEPS``) and measured that a machine can supply none
of them. What it did not produce is the LIST: candidate by candidate, the file a person will have in front of
them, the cell they must fill, the page question they must answer and the competency they must locate first. This
module is that list, and it is DERIVED, not written:

* the five candidates come from the published collection (``test_curricular_internal_medicine_analysis``);
* the required fields come from the validator (``curricular_program.DOCUMENT_FIELDS``), so the worksheet cannot
  ask for a field the declaration does not need or forget one it does;
* the traps come from the collection's own text, read by the previous cycle's harness;
* and the WORKED EXAMPLE of a complete answer is Emergency Medicine's own verified sources -- read from
  ``competency_mapping``, never retyped -- so nobody has to imagine what a filled-in row looks like.

NOTHING IS DOWNLOADED AND NO DOCUMENT IS OPENED. This module builds strings. It has no network import and makes no
model call, measured over its AST like the rest of this package.

AND IT VERIFIES NOTHING. Every row comes back ``AWAITING_A_PERSON_WITH_THE_DOCUMENT``; the only route by which a
verification could enter is the previous cycle's ``attest``, which refuses an incomplete attestation and, with a
complete one, builds the declaration that WOULD result and does not register it.
"""
from __future__ import annotations

from typing import Mapping

import curricular_program as cp
import curricular_sources as cs

VERSION = "CURR5-VERIFICATION-1"
NOT_APPROVED = cs.NOT_APPROVED

#: What every row of this worksheet is until a person fills it in. There is no second state here: filling one in
#: is ``attest``'s business, and ``attest`` registers nothing either.
AWAITING = "AWAITING_A_PERSON_WITH_THE_DOCUMENT"

#: The four things the commission asks the worksheet to name, as its own columns.
COLUMNS = ("pdf", "version", "page", "competency")

COLUMN_QUESTION = {
    "pdf": "Which file, exactly: the URL the collection recorded and the file name at the end of it.",
    "version": ("Which edition, read off the COVER PAGE: the organization that publishes it, the exact title and "
                "the version code with its date. Not the file name, which is where the traps live."),
    "page": ("Which page convention this source will use, and then the page -- by that convention -- where the "
             "located competency is printed. Both, because they are two different answers."),
    "competency": ("Which competency is located first, with its code, its label, its page and at least one "
                   "observable behavior IN THE DOCUMENT'S OWN WORDS."),
}

#: The page question is TWO questions, and Emergency Medicine's own sources are the proof that it is: ACGME's
#: source records ``1-based PDF page, including cover and introduction`` and the R1-04 mapping cites ``pdf_page 7``
#: with the locator ``printed worksheet page 1``. The same element, two numbers, six pages apart. A worksheet that
#: asked only for "the page" would collect one of them and not say which.
PAGE_IS_TWO_ANSWERS = ("the page convention (which numbering this source uses), and the page itself under it. "
                       "Emergency Medicine's verified source shows why: the same milestone element is PDF page 7 "
                       "and printed worksheet page 1.")

#: Which record field each candidate's FIRST located competency should answer to, and why this one. It is the
#: backwards mapping the collection already proposed (§3): not "find where this competency can be observed" but
#: "here is what the simulator records -- write the competency of your document that names it". The field chosen
#: is the one the reference framework's own lexicon binds most directly, so that the first located competency can
#: be checked against something that already works.
FIRST_FIELD = "reasoning.problem_representation"
FIRST_FIELD_WHY = ("It is the field the shared lexicon binds for «the working model before acting», it is the "
                   "first thing the deterministic record carries for a decision, and the reference framework "
                   "already has a competency bound to it -- so the first located competency of a new document can "
                   "be compared with one that works instead of standing alone.")


class VerificationWorksheetError(ValueError):
    """A worksheet that cannot be built as asked."""


def _collection():
    # `TD-505`: los dos son ahora `curricular_source_verification`, un módulo de PRODUCCIÓN. Antes esta cadena pedía
    # la recopilación a `test_curricular_internal_medicine_analysis` y los pasos a
    # `test_curriculum_specialty_separation_analysis`, y por ahí la aplicación importaba dos módulos de prueba.
    import curricular_source_verification as collection
    return collection


def _separation():
    import curricular_source_verification as separation
    return separation


def required_fields() -> dict:
    """What a declaration needs, measured from the validator and not listed here.

    The worksheet asks for exactly these and for nothing else: if ``curricular_program.DOCUMENT_FIELDS`` ever
    changes, this changes with it and a test notices.
    """
    return {"document": list(cp.DOCUMENT_FIELDS),
            "competency": ["code", "label", "locator", "behaviors[*].behavior", "behaviors[*].locator"],
            "read_from": ("curricular_program.DOCUMENT_FIELDS and the signature of "
                          "curricular_program.declare_competency"),
            "supplied_by_a_machine": []}


def worked_example() -> dict:
    """What a COMPLETE row looks like, read from a source somebody actually verified. Never retyped.

    Emergency Medicine's ACGME source and the R1-04 mapping are the example: they carry every cell this worksheet
    asks for, including the two page answers, so a person can see the target rather than infer it.
    """
    import competency_mapping
    source = dict(competency_mapping.SOURCES["acgme_em_2021"])
    cited = next((item for item in competency_mapping.mapping_for_challenge("R1-04")["competency_mapping"]
                  if item.get("source_id") == "acgme_em_2021"), None)
    if cited is None:
        raise VerificationWorksheetError("the worked example's citation is no longer in the mapping")
    return {
        "schema": "curricular_verification_worked_example_v1",
        "what_it_is": ("A source of THIS repository that a person verified on the date it records. It is the shape "
                       "the five candidates have to reach, shown rather than described."),
        "pdf": {"url": source.get("url"), "file": str(source.get("url") or "").rsplit("/", 1)[-1] or None},
        "version": {"organization": source.get("organization"), "document": source.get("document"),
                    "version": source.get("version"), "read_from": "the cover page"},
        "page": {"page_convention": source.get("page_convention"),
                 "page_under_that_convention": cited.get("pdf_page"),
                 "locator_as_the_repository_writes_it": cited.get("source_locator"),
                 "the_two_answers": PAGE_IS_TWO_ANSWERS},
        "competency": {"code": cited.get("code"), "label": cited.get("label"),
                       "element_in_the_documents_own_words": cited.get("element"),
                       "component_observed": cited.get("component_observed"),
                       "evidence_condition": cited.get("evidence_condition"),
                       "level_the_document_describes": cited.get("level_described"),
                       "scope": cited.get("scope")},
        "signature": {"verified_on": source.get("verified_on"),
                      "verified_by": "competency_mapping.SOURCES (this repository's own source table)"},
        "other_editions_it_records": sorted(dict(source.get("other_editions") or {})),
    }


def _row(candidate: Mapping, traps) -> dict:
    """One candidate's worksheet row: the four columns, the signature, the traps and what is still missing."""
    url = str(candidate.get("url") or "")
    missing = [name for name in cp.DOCUMENT_FIELDS
               if not str({"organization": candidate.get("organization"),
                           "document": candidate.get("document"),
                           "version": candidate.get("version_from_the_cover_page"),
                           "url": url, "specialty": candidate.get("specialty"),
                           "verified_on": None, "verified_by": None,
                           "page_convention": None}.get(name) or "").strip()]
    return {
        "candidate": candidate.get("n"), "specialty": candidate.get("specialty"),
        "state": AWAITING,
        "pdf": {"organization": candidate.get("organization"), "document": candidate.get("document"),
                "url": url or None, "file": url.rsplit("/", 1)[-1] or None,
                "question": COLUMN_QUESTION["pdf"]},
        "version": {"as_the_public_page_states_it": candidate.get("version_as_the_public_source_states_it"),
                    "from_the_cover_page": candidate.get("version_from_the_cover_page"),
                    "question": COLUMN_QUESTION["version"]},
        "page": {"page_convention": None, "page_under_that_convention": None,
                 "question": COLUMN_QUESTION["page"], "the_two_answers": PAGE_IS_TWO_ANSWERS},
        "competency": {"code": None, "label": None, "locator": None,
                       "observable_behavior_in_the_documents_own_words": None,
                       "must_answer_to_the_record_field": FIRST_FIELD, "why_that_field": FIRST_FIELD_WHY,
                       "question": COLUMN_QUESTION["competency"]},
        "signature": {"verified_on": None, "verified_by": None},
        "traps_the_collection_left_open": list(traps),
        "fields_still_missing": missing,
        "nobody_opened_it": bool(candidate.get("nobody_opened_it")),
        "how_it_would_enter": ("test_curriculum_specialty_separation_analysis.attest(candidate, attestation) -- "
                               "which refuses an incomplete attestation and registers nothing even when complete."),
    }


def worksheet(*, specialty: str | None = None) -> dict:
    """The worksheet: every candidate, every cell, and the one filled-in example beside them.

    ``specialty`` narrows it to one of the two declarations the split produced. Attribution is each candidate's
    own, as the split left it -- the published collection predates the split (``TD-360``) and this reads the
    candidates' specialty field, it does not re-attribute anything.
    """
    collection, separation = _collection(), _separation()
    rows = []
    for candidate in collection.candidates():
        if specialty is not None and str(candidate.get("specialty")) != str(specialty):
            continue
        rows.append(_row(candidate, separation._traps_for(candidate)))
    if not rows:
        raise VerificationWorksheetError(f"no candidate is attributed to {specialty!r}")
    return {
        "schema": "curricular_verification_worksheet_v1", "version": VERSION,
        "columns": list(COLUMNS), "column_question": dict(COLUMN_QUESTION),
        "steps": [dict(step) for step in separation.VERIFICATION_STEPS],
        "required_fields": required_fields(),
        "rows": rows,
        "worked_example": worked_example(),
        "candidates": len(rows),
        "candidates_declarable_today": 0,
        "fields_a_machine_can_supply": 0,
        "specialties": sorted({str(item["specialty"]) for item in rows}),
        "nothing_was_opened": all(item["nobody_opened_it"] for item in rows),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("A verification. Every row is awaiting a person with the document; no PDF was opened, "
                            "nothing was downloaded, no state was promoted and no competency was located."),
    }


def summary() -> dict:
    """The worksheet reduced to the four columns per candidate: what a person prints and takes to the PDF."""
    found = worksheet()
    return {
        "schema": "curricular_verification_summary_v1", "version": VERSION,
        "rows": [{"candidate": item["candidate"], "specialty": item["specialty"],
                  "pdf": item["pdf"]["file"], "url": item["pdf"]["url"],
                  "document": item["pdf"]["document"],
                  "version_to_confirm": item["version"]["as_the_public_page_states_it"],
                  "page_to_record": "page convention, then the page of the located competency under it",
                  "competency_to_locate": f"the one whose own words name «{FIRST_FIELD}»",
                  "traps": len(item["traps_the_collection_left_open"]),
                  "fields_still_missing": item["fields_still_missing"]}
                 for item in found["rows"]],
        "candidates_declarable_today": found["candidates_declarable_today"],
        "fields_a_machine_can_supply": found["fields_a_machine_can_supply"],
        "approval": NOT_APPROVED,
    }
