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
                "approval": NOT_APPROVED},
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
    return cv.Framework(id=str(declaration["id"]), label=str(declaration["label"]), criteria=tuple(criteria),
                        specialty=str(declaration.get("specialty") or "unspecified"),
                        note=str(declaration.get("note") or NOT_APPROVED), source=source,
                        not_yet_readable=tuple(declaration.get("not_yet_readable") or ()))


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
