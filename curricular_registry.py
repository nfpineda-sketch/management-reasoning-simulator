"""FD-CT-21: the declared programmes. Emergency Medicine as the reference, Internal / Hospital Medicine as the test.

WHY A REGISTRY. A curricular framework is a declaration, and a declaration has to live somewhere a person can
read: which document it came from, whether anyone verified that document, which training levels it covers, and
what it still cannot observe. This module holds those declarations and nothing else -- no competency text of its
own, no threshold, no score.

THE TWO PROGRAMMES, and why they are different on purpose:

* **Emergency Medicine** is the REFERENCE. It is not written here: it is assembled from what this repository
  already verified against the official documents -- ACGME's Emergency Medicine Milestones, the Royal College's
  Emergency Medicine EPA Guide and its Pathway to Competence -- with the challenges, their training year, their
  codes, their observable behaviors and the standing assessment limitation taken verbatim from
  ``competency_mapping`` and ``curriculum``. Its document state is VERIFIED because those documents were verified,
  on the dates the source table records.

* **Internal / Hospital Medicine** is the ADAPTABILITY TEST. Its official document has NOT been obtained or
  verified, so the competencies declared for it here are a **sample written for this test** and are marked
  ``PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM``. The sample exists to answer one question -- what does adding a
  second specialty cost? -- and the answer is: one declaration and no change to any code. A provisional programme
  **may not be used to read a real encounter's evidence for anyone**: ``may_read_evidence`` says no, and a test
  holds that line.

WHAT A PROGRAMME IS NEVER. Approved. Every programme here carries ``NOT_APPROVED_FOR_ASSESSMENT`` until a faculty
decision says otherwise, and no reading built from one scores, ranks or judges anything.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

import curricular_program as cp
import curricular_sources as cs

#: Whether the document behind a programme was verified against the official text.
VERIFIED = "VERIFIED_AGAINST_THE_OFFICIAL_DOCUMENT"
PROVISIONAL = "PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM"

#: What a provisional programme may be used for, said in one line wherever it appears.
PROVISIONAL_NOTE = ("Declared for the adaptability test. Its official document has not been obtained or verified, "
                    "so it may not be used to read any real encounter's evidence, and nothing in it is an "
                    "assessment criterion.")

#: The THREE states of approval, which are not one scale with degrees but three different things. A framework can
#: be approved to be READ formatively without being approved as an instrument that assesses competence, and the
#: second never follows from the first: it is a separate faculty decision about a different question (FD-EM-01).
NOT_APPROVED = cs.NOT_APPROVED
APPROVED_FOR_FORMATIVE_READING = "APPROVED_AS_A_FORMATIVE_READING_FRAMEWORK"
APPROVED_AS_ASSESSMENT_INSTRUMENT = "APPROVED_AS_AN_INSTRUMENT_OF_COMPETENCE_ASSESSMENT"
APPROVAL_LEVELS = (NOT_APPROVED, APPROVED_FOR_FORMATIVE_READING, APPROVED_AS_ASSESSMENT_INSTRUMENT)

APPROVAL_MEANING = {
    NOT_APPROVED: ("Declared, and nothing more. Its reading may be built and inspected; it is not offered to "
                   "anyone as a reading of their encounter."),
    APPROVED_FOR_FORMATIVE_READING: ("A faculty decision that this framework may be READ beside an encounter, as "
                                     "evidence a person interprets. It still scores nothing, establishes no "
                                     "level and settles no competence, and it says nothing about whether the "
                                     "resident may be assessed with it."),
    APPROVED_AS_ASSESSMENT_INSTRUMENT: ("A SEPARATE faculty decision, about a different question: whether this "
                                        "framework may take part in deciding that a competence was or was not "
                                        "demonstrated. It does not follow from formative approval and is not "
                                        "granted by this module."),
}

EMERGENCY_MEDICINE = "EMERGENCY_MEDICINE_REFERENCE"
INTERNAL_HOSPITAL_MEDICINE = "INTERNAL_HOSPITAL_MEDICINE_ADAPTABILITY_TEST"

#: The sample of the adaptability test: three behaviors of one competency, in the words of this test and of no
#: official document. Kept short on purpose -- its job is to prove the mechanism, not to stand in for a curriculum.
_SAMPLE_COMPETENCIES = (
    {"code": "SAMPLE-HM1", "label": "Management of the deteriorating ward patient (sample)",
     "locator": "declared for the adaptability test",
     "behaviors": ({"behavior": "States the working model that explains the deterioration."},
                   {"behavior": "Names the management priority and what they expect of it."},
                   {"behavior": "Specifies what they will reassess and when."})},
)


def _em_competencies() -> list:
    """Emergency Medicine, assembled from what this repository already verified. Nothing is written here."""
    import competency_mapping
    import curriculum
    found = []
    for challenge_id, challenge in curriculum.CHALLENGES.items():
        mapping = competency_mapping.mapping_for_challenge(challenge_id)
        behaviors = [{"behavior": text, "locator": None} for text in mapping.get("observable_behaviors") or ()]
        if not behaviors:
            continue
        competency = cp.declare_competency(
            challenge_id, str(challenge.get("title") or challenge_id),
            "; ".join(str(item.get("source_locator") or item.get("code") or "")
                      for item in mapping.get("competency_mapping") or ()) or None,
            behaviors)
        found.append({**competency, "training_year": challenge.get("year"),
                      "codes": [item.get("code") for item in mapping.get("competency_mapping") or ()],
                      "frameworks": sorted({item.get("framework") for item in
                                            mapping.get("competency_mapping") or () if item.get("framework")}),
                      "assessment_limitation": mapping.get("assessment_limitation")})
    return found


def emergency_medicine() -> dict:
    """The reference programme. Its documents are this repository's own verified sources, carried verbatim."""
    import competency_mapping
    import curriculum
    primary = dict(competency_mapping.SOURCES["acgme_em_2021"])
    document = cp.declare_document(specialty="emergency_medicine", verified_by="competency_mapping.SOURCES",
                                   **{key: primary[key] for key in
                                      ("organization", "document", "version", "url", "verified_on",
                                       "page_convention")})
    program = cp.build(document, _em_competencies())
    return {**program, "program_id": EMERGENCY_MEDICINE, "document_state": VERIFIED,
            "documents": {name: dict(source) for name, source in competency_mapping.SOURCES.items()},
            "curriculum_version": getattr(curriculum, "CURRICULUM_VERSION", None),
            "mapping_version": competency_mapping.MAPPING_VERSION,
            "training_levels": sorted({item["training_year"] for item in program["competencies"]
                                       if item.get("training_year")}),
            "role": "reference"}


def internal_hospital_medicine() -> dict:
    """El marco CANDIDATO de Interna / Hospital Medicine.

    Desde el 2026-12-20 sus competencias son las de `curricular_internal_medicine`, que las estructura con lo que
    el simulador aporta y deja explícito el hueco del código y la localización oficiales. Sigue siendo
    `PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM` —su documento no se pudo obtener— y por tanto **no puede leer
    la evidencia de ningún encuentro real**. La muestra anterior queda sustituida, no borrada: era una muestra y
    esto es un marco candidato, que es un paso distinto.
    """
    document = cp.declare_document(
        organization="(to be supplied by the programme)",
        document="Internal / Hospital Medicine competencies — official document NOT yet obtained",
        version="none", url="(to be supplied)", verified_on="not verified",
        verified_by="nobody: this is the adaptability test, not a source",
        specialty="internal_hospital_medicine", page_convention="(to be supplied)")
    import curricular_internal_medicine as candidate
    competencies = [cp.declare_competency(
        row["official_code"] or f"IM-CANDIDATE-{index + 1}", row["our_wording"],
        row["locator"] or "(to be supplied by whoever verifies the document)",
        [{"behavior": item["behavior"], "locator": "(to be supplied)"} for item in row["behaviors"]])
        for index, row in enumerate(candidate.framework()["competencies"])]
    program = cp.build(document, [{**item, "training_year": None} for item in competencies])
    return {**program, "program_id": INTERNAL_HOSPITAL_MEDICINE, "document_state": PROVISIONAL,
            "documents": {}, "training_levels": [], "role": "adaptability_test",
            "provisional_note": PROVISIONAL_NOTE}


#: The programmes this module declares in code. An intake file NEVER replaces one of these: the reference
#: curriculum of this repository is not something a file in a directory can overwrite.
IN_CODE = (EMERGENCY_MEDICINE, INTERNAL_HOSPITAL_MEDICINE)


def programs() -> dict:
    """Every declared programme, by id: the two declared in code, plus whatever intake files declare.

    An intake is a declaration a PERSON filled in after verifying an official document (``curricular_intake``).
    It goes through the same gate, the same flow and the same reading layer; what it cannot do is replace a
    programme declared here, and an intake that does not pass the gate is not loaded at all.
    """
    found = {EMERGENCY_MEDICINE: emergency_medicine(),
             INTERNAL_HOSPITAL_MEDICINE: internal_hospital_medicine()}
    import curricular_intake as ci
    for program_id, program in ci.declared()["programs"].items():
        if program_id in IN_CODE:
            continue
        found[program_id] = program
    return found


def intake() -> dict:
    """What the intake directory holds today: what it declares, and every refusal with its reason.

    An intake whose id is one this module declares in code is reported here as IGNORED, with the reason: it was
    read, it may even pass the gate, and it still does not replace the programme declared in code.
    """
    import curricular_intake as ci
    found = ci.declared()
    ignored = {program_id: "declared in code by this module: an intake does not replace it"
               for program_id in found["programs"] if program_id in IN_CODE}
    return {**found, "programs": {key: value for key, value in found["programs"].items() if key not in IN_CODE},
            "ignored": ignored}


def approval_of(program: Mapping) -> str:
    """The approval this programme carries today. Declared, never inferred, and never raised by this module."""
    # The approval belongs to the PROGRAMME, which is what a faculty decision is about; the document carries the
    # same default so that a declaration never looks approved on its own.
    program = dict(program or {})
    said = program.get("approval") or dict(program.get("document") or {}).get("approval")
    return said if said in APPROVAL_LEVELS else NOT_APPROVED


def may_be_read_formatively(program: Mapping) -> bool:
    """Whether a faculty decision has said this framework may be read beside an encounter."""
    return approval_of(program) in (APPROVED_FOR_FORMATIVE_READING, APPROVED_AS_ASSESSMENT_INSTRUMENT)


def may_assess_competence(program: Mapping) -> bool:
    """Whether it may take part in deciding that a competence was demonstrated. Formative approval is NOT this,
    and no amount of formative approval becomes it: it is its own decision about its own question."""
    return approval_of(program) == APPROVED_AS_ASSESSMENT_INSTRUMENT


def may_read_evidence(program: Mapping) -> bool:
    """Whether this programme may be used to read a real encounter's evidence. Provisional means no."""
    return dict(program or {}).get("document_state") == VERIFIED


def levels(program: Mapping) -> dict:
    """The training levels this programme covers, and what each one adds. Taken from the curriculum, not invented."""
    found: dict[Any, list] = {}
    for item in dict(program or {}).get("competencies") or ():
        found.setdefault(item.get("training_year"), []).append(item["code"])
    return {level: sorted(codes) for level, codes in sorted(found.items(), key=lambda pair: (pair[0] is None,
                                                                                             pair[0]))}


def select(program: Mapping, *, level: Any = None, competency: str | None = None) -> list:
    """The competencies of this programme at a training level, or one competency by code.

    A level includes the competencies of the levels before it, because a programme's challenges accumulate: that
    is how ``curriculum`` already assigns them, and this reads that, it does not decide it.
    """
    found = []
    for item in dict(program or {}).get("competencies") or ():
        if competency is not None and item["code"] != competency:
            continue
        if level is not None and item.get("training_year") is not None and item["training_year"] > level:
            continue
        found.append(item)
    return found


def framework_for(program: Mapping, *, level: Any = None, rotation: str = ""):
    """The programme at one training level, as a framework that can read a Management Trace.

    A provisional programme is refused here: it may be read as a declaration, never against a real encounter.
    """
    program = dict(program)
    if not may_read_evidence(program):
        raise cp.ProgramError(f"{program.get('program_id')} is provisional: {PROVISIONAL_NOTE}")
    chosen = select(program, level=level)
    if not chosen:
        raise cp.ProgramError("this programme has no competency at that training level")
    narrowed = {**program, "competencies": chosen}
    framework = cp.framework_of(narrowed, training_stage=("" if level is None else f"year {level}"),
                               rotation=rotation)
    return framework


def adaptability() -> dict:
    """What adding a second specialty cost, measured rather than claimed.

    The answer this repository can give today: a declaration. Both programmes go through the same declaration, the
    same binding lexicon, the same reading layer and the same record; neither needed a line of code of its own.
    """
    found = programs()
    return {
        "schema": "curricular_adaptability_v1",
        "programs": {key: {"specialty": dict(item["document"]).get("specialty"),
                           "document_state": item["document_state"],
                           "competencies": len(item["competencies"]), "behaviors": item["behaviors"],
                           "bound": item["bound"], "gaps": len(item["mechanism_gaps"]),
                           "may_read_evidence": may_read_evidence(item),
                           "training_levels": item["training_levels"]}
                     for key, item in found.items()},
        "shared": {"declaration": "curricular_program.declare_document / declare_competency",
                   "binding": "curricular_behaviors.BEHAVIOR_LEXICON",
                   "reading": "curricular_view.interpret",
                   "record": "clinical_trace.read"},
        "what_a_second_specialty_cost": ("One declaration. No module of the simulator changed, no second lexicon, "
                                        "no second reading layer and no change to the record."),
        "approval": cs.NOT_APPROVED,
    }
