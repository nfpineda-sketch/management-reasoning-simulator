"""FD-CT-21: the declared programmes. Emergency Medicine as the reference, Internal and Hospital Medicine as tests.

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

* **Internal Medicine** and **Hospital Medicine** are the ADAPTABILITY TESTS, and since 2026-12-22 they are TWO
  declarations and not one (FD-CURR4-02, closing ``TD-252``). Neither official document has been obtained or
  verified, so the competencies declared for each are a **sample written for this test**, marked
  ``PROVISIONAL_SAMPLE_NOT_AN_OFFICIAL_CURRICULUM``. A provisional programme **may not be used to read a real
  encounter's evidence for anyone**: ``may_read_evidence`` says no, and a test holds that line.

WHY THEY WERE SPLIT, and it is not tidiness. While the two shared one declaration they shared one
``document_state``, so verifying one of the four Internal Medicine candidates would have marked Hospital Medicine
verified as well, and the state could not say which specialty had been verified. The faculty commission of
2026-12-22 asks for ACGME's Internal Medicine Milestones and its Supplemental Guide for the first and the Society
of Hospital Medicine's Core Competencies as a **differentiated framework** for the second: two documents, two
states, two verifications. ``internal_hospital_medicine()`` is kept as the **superseded** combined declaration --
it is not in ``programs()`` any more, it names its two successors, and nothing reads it to decide anything.

WHAT A PROGRAMME IS NEVER. Approved. Every programme here carries ``NOT_APPROVED_FOR_ASSESSMENT`` until a faculty
decision says otherwise, and no reading built from one scores, ranks or judges anything.

AND APPROVAL IS NEVER A FIELD OF A DICTIONARY (2026-12-22, FD-CURR4-05, closing ``TD-251``). ``approval_of`` used
to read ``program["approval"]``, so a hand-made dict that set it to the assessment level made
``may_assess_competence`` answer yes while the six-stage ladder left all six stages ``NOT_GRANTED`` -- two answers
to one question. An approval is now honoured only when the programme carries the DECISION that grants it, with the
same five fields the ladder requires of one and the evidence its stage requires. A claim with no decision, a
decision for another programme, a decision with a malformed date or a claim that disagrees with its own decision
all come back ``NOT_APPROVED_FOR_ASSESSMENT``.
"""
from __future__ import annotations

import re
from typing import Any, Mapping, Sequence

import curricular_program as cp
import curricular_sources as cs

#: Whether the document behind a programme was verified against the official text. The canonical strings live
#: with the DOCUMENT (``curricular_program``), because that is where a declaration states it and where the default
#: has to be fail-closed; these names stay as the registry's own vocabulary.
VERIFIED = cp.VERIFIED
PROVISIONAL = cp.PROVISIONAL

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

#: What a faculty decision must carry for an approval to be honoured at all. The same five fields the six-stage
#: ladder requires of a decision (``test_curriculum_stage_ladder_analysis.DECISION_FIELDS``), because it is the same
#: kind of act: a person, on a date, deciding one thing about one programme.
APPROVAL_DECISION_FIELDS = ("decision_id", "decided_on", "decided_by", "scope", "grants")

#: And the evidence each level's decision must carry, beside those five. It is the evidence the corresponding stage
#: of the ladder requires, minus the two fields that are already decision fields here (``decided_on``,
#: ``decided_by``); a test measures that correspondence instead of trusting this comment.
APPROVAL_DECISION_EVIDENCE: dict = {
    APPROVED_FOR_FORMATIVE_READING: ("program_id", "audience", "when_it_is_shown"),
    APPROVED_AS_ASSESSMENT_INSTRUMENT: ("program_id", "instrument_properties", "appeal_process"),
}

#: What a framework has been authorized to be USED FOR. This is NOT a fourth approval level and not a degree of the
#: three: the levels answer "may this reading be shown beside an encounter / decide a competence?", and this answers
#: "what work may be done with this framework at all?". A framework can be authorized for development work --
#: writing synthetic cases, demonstrating the simulator to faculty -- while both levels stay ungranted, and that is
#: exactly the state of Emergency Medicine today.
NO_DECLARED_USE = "NO_DECLARED_USE_BEYOND_INSPECTION"
DEVELOPMENT_FORMATIVE_USE = "AUTHORIZED_FOR_DEVELOPMENT_FORMATIVE_USE_SYNTHETIC_CASES_AND_FACULTY_DEMONSTRATIONS"
USE_SCOPES = (NO_DECLARED_USE, DEVELOPMENT_FORMATIVE_USE)

USE_SCOPE_MEANING = {
    NO_DECLARED_USE: ("Nobody has said what this framework may be used for. It can be built and inspected, and "
                      "nothing is made with it."),
    DEVELOPMENT_FORMATIVE_USE: ("A faculty decision that this framework may be used for DEVELOPMENT formative "
                                "work: deriving synthetic candidate cases from its competencies and demonstrating "
                                "them to faculty. It is not an approval to read a resident's encounter with it, it "
                                "is not an instrument of summative assessment, and it reaches no resident."),
}

#: The faculty decisions that declare a use scope, written as the decision was worded. A programme that is not here
#: has ``NO_DECLARED_USE``: there is no default, and this module grants nothing by itself.
FACULTY_USE_DECISIONS: dict = {
    # The key is the reference programme's own ``program_id``, written out because the constant is declared further
    # down this same file. A test checks that it matches ``EMERGENCY_MEDICINE``, so that renaming the constant
    # cannot leave this decision pointing at a programme that no longer exists.
    "EMERGENCY_MEDICINE_REFERENCE": {
        "decision_id": "FD-CURR4-01",
        "decided_on": "2026-12-22",
        "decided_by": "faculty",
        "scope": "EMERGENCY_MEDICINE_REFERENCE",
        "grants": DEVELOPMENT_FORMATIVE_USE,
        "as_worded": ("Autorizo continuar con el marco de Medicina de Urgencia para desarrollo formativo, casos "
                      "sintéticos y demostraciones docentes. Esto no constituye aprobación como instrumento de "
                      "evaluación sumativa."),
        "audience": "development work and faculty demonstrations; never a resident",
        "does_not_grant": (APPROVED_FOR_FORMATIVE_READING, APPROVED_AS_ASSESSMENT_INSTRUMENT),
        "what_it_is_not": ("Not an instrument of summative assessment -- the decision says so in its own words -- "
                           "and not a stage of the six-stage ladder: it opens none of them, and the ladder still "
                           "answers NOT_GRANTED to all six."),
    },
}

#: What a programme's competency, behavior and bound counts are counts OF. A provisional programme's numbers are a
#: sample's; the reference programme's come from documents somebody verified. They are not comparable and the
#: measurement says which is which where the numbers are, not only in the document state (FD-IM2-04).
COUNTS_OF_A_DOCUMENT = "COUNTS_OF_A_VERIFIED_OFFICIAL_DOCUMENT"
COUNTS_OF_A_SAMPLE = "COUNTS_OF_A_SAMPLE_WRITTEN_FOR_THE_ADAPTABILITY_TEST_NOT_OF_A_CURRICULUM"

EMERGENCY_MEDICINE = "EMERGENCY_MEDICINE_REFERENCE"
#: The combined declaration, SUPERSEDED on 2026-12-22 by the two below. Kept readable, out of ``programs()``.
INTERNAL_HOSPITAL_MEDICINE = "INTERNAL_HOSPITAL_MEDICINE_ADAPTABILITY_TEST"
INTERNAL_MEDICINE = "INTERNAL_MEDICINE_ADAPTABILITY_TEST"
HOSPITAL_MEDICINE = "HOSPITAL_MEDICINE_ADAPTABILITY_TEST"

#: The date the combined declaration was split, and what replaced it.
SPLIT_ON = "2026-12-22"
SUPERSEDED_BY_THE_SPLIT = (INTERNAL_MEDICINE, HOSPITAL_MEDICINE)

#: Los programas que ESTE modulo declara en codigo. 2026-12-28 (`TD-526`): `IN_CODE` y `intake()` se perdieron en la
#: reescritura del modulo del 2026-12-22 (`0062b46`), que lo llevo de 273 a 496 lineas; `curricular_intake.py` siguio
#: existiendo y sus pruebas siguieron exigiendolos, asi que la capacidad quedo sin puerta: un directorio de entrada
#: podia declarar un programa que este modulo declara en codigo y nada lo marcaba como ignorado. Se restauran, con el
#: conjunto AL DIA: la separacion del 2026-12-22 anadio los dos programas que sustituyeron al combinado, y el
#: combinado sigue declarado aqui aunque `programs()` ya no lo sirva.
IN_CODE = (EMERGENCY_MEDICINE, INTERNAL_HOSPITAL_MEDICINE, INTERNAL_MEDICINE, HOSPITAL_MEDICINE)
SPLIT_NOTE = ("Internal Medicine and Hospital Medicine were declared together until 2026-12-22, so they shared one "
              "document state and verifying one document would have marked both verified. They are now two "
              "declarations with two documents, two states and two verifications (FD-CURR4-02, TD-252). This "
              "declaration is kept readable and is not used to decide anything.")

#: The samples of the adaptability tests: three behaviors of one competency each, in the words of THIS TEST and of
#: no official document. Kept short on purpose -- their job is to prove the mechanism, not to stand in for a
#: curriculum. The three behavior texts are deliberately the SAME in both: what differentiates the two programmes is
#: the document each one points at, its specialty key and the scope its own document declares -- not sample words
#: this repository wrote, which say nothing about either specialty (FD-CURR4-03).
_SAMPLE_BEHAVIORS = ({"behavior": "States the working model that explains the deterioration."},
                     {"behavior": "Names the management priority and what they expect of it."},
                     {"behavior": "Specifies what they will reassess and when."})

_IM_SAMPLE = ({"code": "SAMPLE-IM1", "label": "Management of the deteriorating inpatient (sample)",
               "locator": "declared for the adaptability test", "behaviors": _SAMPLE_BEHAVIORS},)
_HM_SAMPLE = ({"code": "SAMPLE-HM1", "label": "Management of the deteriorating ward patient (sample)",
               "locator": "declared for the adaptability test", "behaviors": _SAMPLE_BEHAVIORS},)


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
                                   document_state=VERIFIED,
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


def _provisional_program(*, program_id: str, specialty: str, document: str, organization: str,
                         candidates: Sequence[int], sample: Sequence[Mapping],
                         scope_the_document_declares: str | None = None) -> dict:
    """One provisional adaptability test: its own document, its own state, its own sample.

    The organization and the title are what the published collection carries from the organizations' public pages;
    **nobody has opened any of these documents for this project**, so the version is none, the page convention is
    unread and the verification is explicitly nobody's. ``document_state`` is PROVISIONAL, which is what keeps this
    programme away from any real encounter's evidence.
    """
    declared = cp.declare_document(
        organization=organization, document=document,
        version="none: the cover page decides it, and nobody has read one",
        url=f"see docs/PHASE3_IM_HM_DOCUMENT_COLLECTION.md, candidate(s) "
            f"{', '.join(str(item) for item in candidates)}",
        verified_on="not verified",
        verified_by="nobody: the verification procedure is prepared and has not been carried out",
        specialty=specialty, page_convention="(to be read off the document)",
        document_state=PROVISIONAL)
    competencies = [cp.declare_competency(item["code"], item["label"], item["locator"], item["behaviors"])
                    for item in sample]
    program = cp.build(declared, [{**item, "training_year": None} for item in competencies])
    return {**program, "program_id": program_id, "document_state": PROVISIONAL,
            "documents": {}, "training_levels": [], "role": "adaptability_test",
            "candidate_documents": list(candidates),
            "provisional_note": PROVISIONAL_NOTE,
            **({"scope_the_document_declares_of_itself": scope_the_document_declares}
               if scope_the_document_declares else {})}


def internal_medicine() -> dict:
    """Internal Medicine, the first adaptability test. ACGME's Milestones and Supplemental Guide, neither opened."""
    return _provisional_program(
        program_id=INTERNAL_MEDICINE, specialty="internal_medicine",
        organization="ACGME (as the published collection records it from the public page)",
        document=("Internal Medicine Milestones (2.0) and Internal Medicine Supplemental Guide — official "
                  "documents NOT yet obtained or verified"),
        candidates=(1, 2), sample=_IM_SAMPLE)


def hospital_medicine() -> dict:
    """Hospital Medicine, the second adaptability test, as a DIFFERENTIATED framework.

    Differentiated is not a word about its sample: it is the Society of Hospital Medicine's own document, which the
    published collection records as saying of itself that it is not a practice guideline or a standard of care and
    that its paediatric content is published separately. That statement travels with the declaration so that any
    reading ever built from it carries it too.
    """
    return _provisional_program(
        program_id=HOSPITAL_MEDICINE, specialty="hospital_medicine",
        organization="Society of Hospital Medicine (as the published collection records it from the public page)",
        document=("The Core Competencies in Hospital Medicine — 2017 Revision — official document NOT yet "
                  "obtained or verified"),
        candidates=(5,), sample=_HM_SAMPLE,
        scope_the_document_declares=("The collection records that the Core Competencies say of themselves that "
                                     "they are not practice guidelines or a standard of care, and that their "
                                     "paediatric content is published separately. Unverified, like everything "
                                     "else about this document, and it must accompany any reading built with it."))


def internal_hospital_medicine() -> dict:
    """The SUPERSEDED combined declaration. Readable, named by its two successors, and used to decide nothing."""
    document = cp.declare_document(
        organization="(to be supplied by the programme)",
        document="Internal / Hospital Medicine competencies — official document NOT yet obtained",
        version="none", url="(to be supplied)", verified_on="not verified",
        verified_by="nobody: this is the adaptability test, not a source",
        specialty="internal_hospital_medicine", page_convention="(to be supplied)",
        document_state=PROVISIONAL)
    # 2026-12-28 (`TD-529`): esto se construia desde `_HM_SAMPLE`, la muestra de UNA competencia de Hospital Medicine,
    # asi que la declaracion superada se leia como algo que nunca fue. Una declaracion superada se conserva LEGIBLE
    # --esa es la palabra de la decision del 2026-12-22-- y legible quiere decir como era: sus seis competencias
    # candidatas, las que `curricular_internal_medicine` declara. Sigue sin poder decidir nada: es provisional, no lee
    # evidencia de ningun encuentro y `programs()` no la sirve.
    import curricular_internal_medicine as _im
    competencies = [cp.declare_competency(
        row["official_code"] or f"IM-CANDIDATE-{index + 1}", row["our_wording"],
        row["locator"] or "(to be supplied by whoever verifies the document)",
        [{"behavior": item["behavior"], "locator": "(to be supplied)"} for item in row["behaviors"]])
        for index, row in enumerate(_im.framework()["competencies"])]
    program = cp.build(document, [{**item, "training_year": None} for item in competencies])
    return {**program, "program_id": INTERNAL_HOSPITAL_MEDICINE, "document_state": PROVISIONAL,
            "documents": {}, "training_levels": [], "role": "adaptability_test",
            "provisional_note": PROVISIONAL_NOTE,
            "superseded_on": SPLIT_ON, "superseded_by": list(SUPERSEDED_BY_THE_SPLIT),
            "why_it_was_superseded": SPLIT_NOTE}


def intake() -> dict:
    """Lo que el directorio de entrada declara hoy, y cada rechazo con su motivo.

    Una entrada cuyo identificador este modulo ya declara en codigo se reporta como IGNORADA, con el motivo: se leyo,
    puede incluso pasar la compuerta, y aun asi no reemplaza al programa declarado en codigo.
    """
    import curricular_intake as ci
    found = ci.declared()
    ignored = {program_id: "declared in code by this module: an intake does not replace it"
               for program_id in found["programs"] if program_id in IN_CODE}
    return {**found, "programs": {key: value for key, value in found["programs"].items() if key not in IN_CODE},
            "ignored": ignored}


def programs() -> dict:
    """Todo programa declarado, por identificador: los que este modulo declara en codigo, mas lo que declaren los
    archivos de entrada. La declaracion combinada superada no es uno de ellos.

    Una entrada es una declaracion que una PERSONA llena despues de verificar un documento oficial
    (``curricular_intake``). Pasa por la misma compuerta, el mismo flujo y la misma capa de lectura; lo que no puede
    hacer es reemplazar un programa declarado aqui, y una entrada que no pasa la compuerta no se carga en absoluto.

    2026-12-28 (`TD-526`): la reescritura del 2026-12-22 dejo de leer el directorio de entrada, asi que una
    especialidad nueva no podia entrar al registro por su archivo --que es lo unico que hace falta para agregar una--.
    Se restaura la lectura, con los programas en codigo de hoy.
    """
    found = {EMERGENCY_MEDICINE: emergency_medicine(),
             INTERNAL_MEDICINE: internal_medicine(),
             HOSPITAL_MEDICINE: hospital_medicine()}
    import curricular_intake as ci
    for program_id, program in ci.declared()["programs"].items():
        if program_id in IN_CODE:
            continue
        found[program_id] = program
    return found


def superseded_programs() -> dict:
    """Declarations this registry keeps readable and no longer offers. Nothing is decided from one."""
    return {INTERNAL_HOSPITAL_MEDICINE: internal_hospital_medicine()}


def approval_decision_of(program: Mapping) -> dict | None:
    """The faculty decision this programme carries, VALIDATED, or None. Fail closed in every direction.

    A decision has to name itself, its date in ``AAAA-MM-DD``, who decided it, its scope and which level it grants,
    and it has to carry the evidence that level's decision requires -- the same demand the six-stage ladder makes.
    It also has to be about THIS programme: ``evidence['program_id']`` must be the programme's own id, so a
    decision copied from elsewhere grants nothing here.
    """
    program = dict(program or {})
    said = dict(program.get("approval_decision") or {})
    if not said:
        return None
    if any(not str(said.get(name) or "").strip() for name in APPROVAL_DECISION_FIELDS):
        return None
    if said["grants"] not in APPROVAL_DECISION_EVIDENCE:
        return None
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(said["decided_on"])):
        return None
    evidence = dict(said.get("evidence") or {})
    if any(not str(evidence.get(name) or "").strip()
           for name in APPROVAL_DECISION_EVIDENCE[said["grants"]]):
        return None
    if str(evidence.get("program_id")) != str(program.get("program_id") or ""):
        return None
    return {**said, "evidence": evidence}


def approval_of(program: Mapping) -> str:
    """The approval this programme carries today, from the DECISION that grants it and from nothing else.

    Until 2026-12-22 this read the ``approval`` field of the programme dictionary, so a dictionary that set the
    field answered yes while the six-stage ladder answered no to all six (``TD-251``). The field is now a CLAIM: it
    is honoured only when the decision is there, and a claim that disagrees with its own decision grants nothing.
    """
    program = dict(program or {})
    decision = approval_decision_of(program)
    if decision is None:
        return NOT_APPROVED
    claimed = program.get("approval") or dict(program.get("document") or {}).get("approval")
    if claimed in APPROVAL_LEVELS and claimed != decision["grants"]:
        return NOT_APPROVED
    return decision["grants"]


def why_not_approved(program: Mapping) -> str:
    """Why this programme carries no approval, in the words of whoever has to supply what is missing."""
    program = dict(program or {})
    said = dict(program.get("approval_decision") or {})
    if not said:
        claimed = program.get("approval")
        return (f"{program.get('program_id')}: it claims {claimed!r} and carries no faculty decision. An approval "
                f"is a decision with {', '.join(APPROVAL_DECISION_FIELDS)} and the evidence its level requires, "
                f"not a field of a dictionary."
                if claimed in (APPROVED_FOR_FORMATIVE_READING, APPROVED_AS_ASSESSMENT_INSTRUMENT) else
                f"{program.get('program_id')}: nobody has decided anything about it. {APPROVAL_MEANING[NOT_APPROVED]}")
    if approval_decision_of(program) is None:
        return (f"{program.get('program_id')}: its decision is not one this registry can honour -- a missing field, "
                f"a date that is not AAAA-MM-DD, a level that is not one of the two, missing evidence, or a "
                f"decision whose scope names another programme.")
    return (f"{program.get('program_id')}: its decision grants {approval_decision_of(program)['grants']} and the "
            f"programme claims {program.get('approval')!r}. Two answers in one declaration are no approval.")


def use_scope_of(program: Mapping | str) -> str:
    """What this framework has been authorized to be used FOR. Declared, never inferred, never a default."""
    said = dict(use_decision_of(program) or {})
    grants = said.get("grants")
    return grants if grants in USE_SCOPES else NO_DECLARED_USE


def use_decision_of(program: Mapping | str) -> dict | None:
    """The decision behind that scope, as it was worded, or None.

    2026-12-29 (punto 7 del mandato): una decisión de alcance de uso puede venir de este diccionario --donde ya
    vivía-- o de un **archivo de decisión** que una persona docente llenó (``curricular_chain.decisions``). El
    motivo es el mismo que llevó a ``TD-526`` a restaurar la lectura del directorio de entrada: declarar una
    especialidad costaba un archivo de datos, pero autorizar su uso para diseñar casos exigía **editar este
    módulo**, y quien toma una decisión docente no es quien edita módulos. Las decisiones escritas aquí **mandan**:
    un archivo no reemplaza una decisión que este módulo ya declara. Y la puerta del archivo sólo deja pasar el
    alcance de desarrollo: ningún nivel de aprobación y ninguna etapa de la escalera se conceden por esa ruta.
    """
    program_id = program if isinstance(program, str) else str(dict(program or {}).get("program_id") or "")
    said = FACULTY_USE_DECISIONS.get(program_id)
    if said:
        return dict(said)
    from curricular_chain import decisions as cd
    found = cd.decision_for(program_id)
    return dict(found) if found else None


def may_be_used_for_synthetic_cases(program: Mapping) -> bool:
    """Whether synthetic candidate cases may be DERIVED from this framework's competencies.

    Two things, and both are required: a faculty decision that authorized development formative use, and a document
    somebody verified. A provisional sample stays out by the second, even if a decision ever named it.
    """
    return use_scope_of(program) == DEVELOPMENT_FORMATIVE_USE and may_read_evidence(program)


def may_be_used_with_residents(program: Mapping) -> bool:
    """Never, from this module. No scope and no approval here reaches a resident; that decision lives elsewhere."""
    return False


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
                           # the two questions that are NOT the same question (FD-CURR4-01, FD-CURR4-05)
                           "use_scope": use_scope_of(item), "approval": approval_of(item),
                           "may_be_used_for_synthetic_cases": may_be_used_for_synthetic_cases(item),
                           "may_assess_competence": may_assess_competence(item),
                           # WHAT THE THREE COUNTS ABOVE ARE COUNTS OF (2026-12-21, FD-IM2-04). Side by side, the
                           # reference's 11/33/29 and the adaptability test's 1/3/3 read as two curricula, and one
                           # of them is a sample written for this test. The document state says so, in a string a
                           # reader has to decode; this says it where the numbers are.
                           "counts_are_of": (COUNTS_OF_A_DOCUMENT if may_read_evidence(item)
                                             else COUNTS_OF_A_SAMPLE),
                           "training_levels": item["training_levels"]}
                     for key, item in found.items()},
        "shared": {"declaration": "curricular_program.declare_document / declare_competency",
                   "binding": "curricular_behaviors.BEHAVIOR_LEXICON",
                   "reading": "curricular_view.interpret",
                   "record": "clinical_trace.read"},
        "what_a_second_specialty_cost": ("One declaration. No module of the simulator changed, no second lexicon, "
                                        "no second reading layer and no change to the record."),
        # And what SPLITTING one declaration into two cost (2026-12-22, FD-CURR4-02): one more declaration, by the
        # same route. The superseded combined declaration stays readable and decides nothing.
        "superseded": {key: {"superseded_on": item.get("superseded_on"),
                             "superseded_by": item.get("superseded_by"),
                             "why": item.get("why_it_was_superseded")}
                       for key, item in superseded_programs().items()},
        "what_the_split_cost": ("One more declaration. The two specialties now carry two documents, two document "
                               "states and two verifications, and no module of the simulator branched on either."),
        "approval": cs.NOT_APPROVED,
    }
