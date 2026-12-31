"""FD-CT-14: where a curricular framework COMES FROM, without building a second curriculum.

THE PROBLEM. ``curricular_view`` can read a Management Trace from any declared framework, but its two frameworks
are hand-written examples. A programme's real curriculum is not hand-written here: this repository already holds
it, verified against the official documents, and a second copy of it would be a second system that drifts.

WHAT ALREADY EXISTS, and is reused unchanged:

* ``competency_mapping`` -- the official documents themselves (``SOURCES``: organization, document, version, URL,
  the date it was verified and the page convention), the codes and links of each challenge, its **observable
  behaviors**, and the standing ``ASSESSMENT_LIMITATION`` that every reading must carry;
* ``curriculum`` -- the challenges, each with its training ``year`` and its ``evidence_fields``: the fields of the
  encounter's own record where that challenge's evidence can be;
* ``objectives`` -- the objectives, their scope, their observation target and the limitation of each.

WHAT THIS MODULE ADDS, and only this: the BRIDGE from those declarations to the fields of a Management Trace, and
the honest report of where that bridge does not reach yet. It holds no competency, no behavior, no target and no
threshold of its own, and it turns nothing into a score: a framework built here reads a record, exactly as a
hand-written one does, and says of no conduct that it was right or wrong.

TWO THINGS IT NEVER DOES.

* It never invents a reading. An evidence field with no declared path into the record becomes a **gap**, listed
  apart (``not_yet_readable``), never a criterion that would silently report "no evidence in this record".
* It never approves anything. Every framework it builds carries ``NOT_APPROVED_FOR_ASSESSMENT``: a curricular
  document is not an assessment criterion until a faculty decision says so.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import curricular_view as cv

#: What a framework built from this repository's own curriculum is, and is not, until a faculty decision says
#: otherwise. It travels with every framework and every reading built here.
NOT_APPROVED = "NOT_APPROVED_FOR_ASSESSMENT"

#: The document states, re-exported from where they are declared (``curricular_program``) so that a declaration
#: written against this module does not have to spell the strings itself. They are NOT redefined here.
VERIFIED = "VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT"
NOT_VERIFIED = "NOT_VERIFIED_AGAINST_AN_OFFICIAL_DOCUMENT"

#: The BRIDGE, and the only thing declared here: which field of a Management Trace can carry the evidence of each
#: of the curriculum's own evidence fields (``curriculum.CHALLENGES[...]["evidence_fields"]``). It is a reading
#: declaration, not a judgment, and a field that is not here is reported as a gap rather than guessed.
EVIDENCE_FIELD_PATHS: dict = {
    "working_model": ("reasoning.problem_representation",),
    "management_priority": ("priority",),
    "expected_effect": ("expected_by_resident",),
    "reassessment": ("reassessment.resident", "reassessment.timing"),
}

#: Evidence the curriculum asks for that a Management Trace does NOT hold, with why. These are not absences of
#: conduct: they are places where this bridge does not reach, and they are the input to deciding what a record or
#: an encounter would have to carry for that behavior to be observable at all.
KNOWN_GAPS: dict = {
    "reflection": ("The post-encounter reflection is a separate layer of the attempt, written after the encounter "
                   "closed. It is not a decision of the encounter and this record does not carry it."),
}


class CurricularSourceError(ValueError):
    """A declaration that cannot be turned into a framework."""


def _document_state(said: Mapping) -> tuple:
    """(state, may_read_evidence) for a declaration, FAIL CLOSED.

    The canonical state strings belong to the DOCUMENT (``curricular_program``) and are imported here at call
    time, because that module imports this one. A declaration that says nothing gets ``NOT_VERIFIED``: before
    2026-12-21 it got nothing at all, and ``curricular_view.interpret`` -- which then refused only an explicit
    ``False`` -- read a real encounter's evidence from a curriculum nobody had verified. Measured on the code of
    this repository, not supposed: a four-line declaration with a document title and a version reached a real
    trace and every criterion of it reported evidence.
    """
    import curricular_program as cp
    said = dict(said or {})
    state = str(said.get("document_state") or "").strip()
    if state and state not in cp.DOCUMENT_STATES:
        raise CurricularSourceError(f"{state!r} is not a document state: {', '.join(cp.DOCUMENT_STATES)}")
    state = state or cp.NOT_VERIFIED
    if state == cp.VERIFIED:
        # A declaration that CLAIMS a verification must say who made it and when, exactly as this repository's own
        # source table does (``competency_mapping.SOURCES``) and as ``curricular_program.declare_document`` already
        # requires of a document. Without that, "VERIFIED" is a word a declaration gave itself, and the one thing
        # this flag buys is reading a real encounter's evidence.
        missing = [name for name in ("verified_on", "verified_by") if not str(said.get(name) or "").strip()]
        if missing:
            raise CurricularSourceError(
                f"a framework that declares {cp.VERIFIED} must say {' and '.join(missing)}: a verification nobody "
                f"signed and dated is not a verification")
        # And the date has to be a date. Non-empty was not enough: "not verified" is a non-empty string, and this
        # gate is one of the two that decide ``may_read_evidence``. Each gate protects alone, so the same narrowing
        # lives in ``curricular_program.declare_document``; the rule itself is that module's, not a second copy.
        problem = cp.verification_date_problem(said.get("verified_on"))
        if problem:
            raise CurricularSourceError(problem)
    return state, cp.may_read_evidence(state)


def _paths_for(field: str) -> tuple:
    return tuple(EVIDENCE_FIELD_PATHS.get(str(field)) or ())


def gaps_of(fields: Sequence[str]) -> list:
    """Which of these evidence fields this bridge cannot read, and why. Reported, never silently empty."""
    found = []
    for field in fields:
        if _paths_for(field):
            continue
        found.append({"evidence_field": str(field),
                      "why": KNOWN_GAPS.get(str(field), "No field of a Management Trace is declared for it.")})
    return found


def _measured_verification(mapping: Mapping) -> dict:
    """Whether this repository's own curriculum may read evidence, read from its source table and its mapping.

    Two things have to hold, and both are read, never declared here: every document of
    ``competency_mapping.SOURCES`` carries the date somebody verified it, and this challenge's mapping actually
    cites at least one competency of those documents. A framework built from a mapping that cites nothing is a
    framework with no document behind it, whatever the table says.
    """
    import competency_mapping
    import curricular_program as cp
    dated = [name for name, source in competency_mapping.SOURCES.items()
             if str(dict(source).get("verified_on") or "").strip()]
    cites = [item for item in dict(mapping or {}).get("competency_mapping") or () if dict(item).get("code")]
    verified = len(dated) == len(competency_mapping.SOURCES) and bool(cites)
    state = cp.VERIFIED if verified else cp.NOT_VERIFIED
    return {"document_state": state, "may_read_evidence": cp.may_read_evidence(state),
            # who verified it and when, carried so that this framework says it as plainly as a declaration must
            "verified_by": "competency_mapping.SOURCES" if verified else "nobody",
            "verified_on": (max(str(dict(competency_mapping.SOURCES[name]).get("verified_on")) for name in dated)
                            if verified else "never"),
            "verification_measured_from": {"sources_with_a_verification_date": sorted(dated),
                                           "sources_declared": sorted(competency_mapping.SOURCES),
                                           "codes_this_challenge_cites": [dict(item).get("code") for item in cites]}}


def framework_from_challenge(challenge_id: str, *, label: str | None = None) -> cv.Framework:
    """A framework built from THIS repository's own curriculum, for one challenge.

    Its criteria are the challenge's own evidence fields, each reading the trace fields declared above; its
    observable behaviors, competency codes and source documents come from ``competency_mapping`` unchanged. What
    the bridge cannot read is not a criterion: it is a gap, listed on the framework.
    """
    import competency_mapping
    import curriculum

    challenge = dict(curriculum.CHALLENGES.get(str(challenge_id)) or {})
    if not challenge:
        raise CurricularSourceError(f"{challenge_id!r} is not a challenge of this curriculum")
    mapping = competency_mapping.mapping_for_challenge(str(challenge_id))
    behaviors = list(mapping.get("observable_behaviors") or ())
    fields = list(challenge.get("evidence_fields") or ())
    criteria = []
    for field in fields:
        paths = _paths_for(field)
        if not paths:
            continue
        criteria.append(cv.Criterion(
            id=f"{challenge_id}·{field}", label=field.replace("_", " "),
            question=str(challenge.get("objective") or ""), reads=paths))
    if not criteria:
        raise CurricularSourceError(f"{challenge_id}: no evidence field of this challenge can be read yet")
    return cv.Framework(
        id=f"CURRICULUM::{challenge_id}", label=label or str(challenge.get("title") or challenge_id),
        criteria=tuple(criteria), specialty="as declared by the source documents of this repository",
        note=("Built from this repository's own curriculum (curriculum.CHALLENGES, "
              "competency_mapping.CHALLENGE_MAPPINGS). " + NOT_APPROVED),
        source={"challenge_id": str(challenge_id), "training_year": challenge.get("year"),
                "curriculum_version": getattr(curriculum, "CURRICULUM_VERSION", None),
                "mapping_version": mapping.get("mapping_version"),
                "competency_mapping": list(mapping.get("competency_mapping") or ()),
                "observable_behaviors": behaviors,
                "assessment_limitation": mapping.get("assessment_limitation"),
                "approval": NOT_APPROVED,
                # The verification state of THIS repository's own curriculum, MEASURED rather than asserted: the
                # documents of ``competency_mapping.SOURCES`` each carry the date somebody verified them, and this
                # challenge's mapping cites them. If either ever stops being true the state falls back to
                # NOT_VERIFIED by itself and this framework stops reading evidence -- it does not keep a stale yes.
                **_measured_verification(mapping)},
        not_yet_readable=tuple(gaps_of(fields)))


def framework_from_declaration(declaration: Mapping) -> cv.Framework:
    """A framework from a declaration a programme writes as DATA (a dict, or a JSON file read into one).

    Required: ``id``, ``label`` and ``criteria`` (each with ``id``, ``label``, ``question`` and ``reads``).
    Optional and recorded as given: ``specialty``, ``training_stage``, ``rotation``, ``source`` (the document the
    criteria come from) and ``not_yet_readable``. Nothing is inferred, and a path that is not a field of a trace
    step fails HERE, when the framework is declared.
    """
    declaration = dict(declaration or {})
    for key in ("id", "label", "criteria"):
        if not declaration.get(key):
            raise CurricularSourceError(f"a framework declaration needs {key!r}")
    criteria = []
    for item in declaration["criteria"]:
        item = dict(item or {})
        for key in ("id", "label", "question", "reads"):
            if not item.get(key):
                raise CurricularSourceError(f"{declaration['id']}: a criterion needs {key!r}")
        criteria.append(cv.Criterion(id=str(item["id"]), label=str(item["label"]),
                                     question=str(item["question"]), reads=tuple(item["reads"])))
    source: dict[str, Any] = dict(declaration.get("source") or {})
    for key in ("training_stage", "rotation"):
        if declaration.get(key) is not None:
            source[key] = declaration[key]
    source.setdefault("approval", NOT_APPROVED)
    # The verification state travels INTO every declared framework, always, and the answer is computed from the
    # state rather than taken from whoever wrote the declaration: a declaration cannot assert ``may_read_evidence``
    # while declaring a document nobody verified. Omitting the state is NOT_VERIFIED, and NOT_VERIFIED may not read
    # a real encounter's evidence by any route (FD-CT-21).
    if declaration.get("document_state") is not None:
        source["document_state"] = declaration["document_state"]
    state, permitted = _document_state(source)
    source["document_state"], source["may_read_evidence"] = state, permitted
    return cv.Framework(id=str(declaration["id"]), label=str(declaration["label"]), criteria=tuple(criteria),
                        specialty=str(declaration.get("specialty") or "unspecified"),
                        note=str(declaration.get("note") or NOT_APPROVED), source=source,
                        not_yet_readable=tuple(declaration.get("not_yet_readable") or ()))


#: The fields by which a framework CLAIMS to come from a curricular document. A framework that names any of them
#: is saying "my criteria are a programme's, read from its document" -- and from that moment it must also say
#: whether anybody verified that document. A framework that names NONE of them claims no document: the two example
#: declarations of ``curricular_view`` are of that kind, they are that module's own illustrations and cite no
#: programme, and they are what the published example record reads with.
DOCUMENT_CLAIM_FIELDS = ("organization", "document", "url", "verified_on", "verified_by", "document_state")


def claims_a_curricular_document(framework) -> bool:
    """Whether this framework says its criteria come from a programme's curricular document."""
    said = dict(getattr(framework, "source", None) or {})
    return any(str(said.get(name) or "").strip() for name in DOCUMENT_CLAIM_FIELDS)


def may_read_evidence(framework) -> bool:
    """Whether this framework may read a REAL encounter's evidence. Fail closed, in three steps:

    * an affirmative ``may_read_evidence: True`` in its own source is a yes -- and every builder of this module
      computes that flag from the document's state, never from whoever wrote the declaration;
    * an explicit ``False`` is a no, as it has been since FD-CT-21;
    * **nothing at all** is a no as well, for any framework that claims a curricular document. That third case is
      the one that was open: ``curricular_view.interpret`` refuses only an explicit ``False``, so until
      2026-12-21 a declaration carrying a document title and a version -- and no verification -- reached a real
      trace through ``framework_from_declaration`` and reported evidence on every criterion. Measured on this
      repository's own code, not supposed.

    A framework that claims NO document is left to the reading layer's own rule: it is not a programme's
    curriculum, so there is no document for anyone to have verified, and refusing it would refuse the examples
    the published record is built from.
    """
    said = dict(getattr(framework, "source", None) or {})
    if said.get("may_read_evidence") is True:
        return True
    if said.get("may_read_evidence") is False:
        return False
    return not claims_a_curricular_document(framework)


def why_it_may_not_read(framework) -> str:
    """The refusal, in the words the person who has to fix it needs."""
    said = dict(getattr(framework, "source", None) or {})
    if said.get("may_read_evidence") is False:
        return (f"{getattr(framework, 'id', '?')}: its curricular document was not verified "
                f"({said.get('document_state')}), so it may not read a real encounter's evidence.")
    return (f"{getattr(framework, 'id', '?')}: it names a curricular document and does not say whether that "
            f"document was verified. An unanswered question is not a verification, so it may not read a real "
            f"encounter's evidence.")


def read(trace: Mapping, framework):
    """THE gate: read a real encounter's record from a declared framework, or refuse.

    This is ``curricular_view.interpret`` with the verification enforced in front of it, and it is what every
    route of this layer that touches a real encounter goes through -- including the store that persists an
    interpretation beside an attempt (``clinical_trace_store.interpret``). The reading layer itself is NOT
    changed: its bytes are fingerprinted inside the published example record, and a record already sealed is not
    rewritten to add a check (FD-RECORD-01).
    """
    if not may_read_evidence(framework):
        raise CurricularSourceError(why_it_may_not_read(framework))
    return cv.interpret(trace, framework)


def catalogue() -> dict:
    """What a framework could be built from today, with the gaps named. A map of the ground, not an assessment."""
    import competency_mapping
    import curriculum

    found = {}
    for challenge_id, challenge in curriculum.CHALLENGES.items():
        fields = list(challenge.get("evidence_fields") or ())
        mapping = competency_mapping.CHALLENGE_MAPPINGS.get(challenge_id) or {}
        found[challenge_id] = {
            "title": challenge.get("title"), "training_year": challenge.get("year"),
            "evidence_fields": fields,
            "readable_now": [field for field in fields if _paths_for(field)],
            "not_yet_readable": gaps_of(fields),
            "observable_behaviors": len(mapping.get("observable_behaviors") or ()),
            "approval": NOT_APPROVED,
        }
    return found
