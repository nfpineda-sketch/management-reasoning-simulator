"""FD-CURR5: the CANDIDATE catalogue -- clinical variants, original proposals, and what each one needs reviewed.

THE COMMISSION (faculty, 2026-12-22, literal): «**variantes clínicas de casos existentes**; **propuestas de casos
originales basadas en necesidades curriculares**; … Puedes generar nuevas narrativas clínicas **como candidatos no
aprobados**, dejando explícito qué requiere revisión.»

THREE KINDS OF CANDIDATE, and they are not degrees of one thing:

* ``SYNTHETIC_COMPOSITION`` -- a new patient composed from the reviewed material of a family. The previous cycle
  built the first one (``synthetic_pneumonia_61f_candidate_v1``) and this catalogue carries it unchanged;
* ``CLINICAL_VARIANT`` -- the SAME patient of an existing bank case, arriving differently. Its narrative comes
  entirely from that one case, so nothing is mixed; what changes is one declared axis, the arrival, inside the
  envelope the family already shows. The question it puts to a reviewer is therefore a narrow one: does the reused
  narrative still fit a patient who arrives like this?
* ``ORIGINAL_PROPOSAL`` -- a candidate derived from a measured CURRICULAR NEED (``needs()``), not from a family
  somebody felt like extending. The need this catalogue answers is the one ``curriculum.py`` already wrote down:
  three competencies of the reference framework run on the legacy engine, declare no clinical context and are
  withheld from automatic assignment, and their code "is kept for the migration that would re-express their
  scenario on the common core".

WHAT EVERY CANDIDATE IS. ``SYNTHETIC_CANDIDATE_CASE_NOT_AUTHORIZED_FOR_RESIDENTS``, built by the previous cycle's
generator with its five coherence gates and its arrival envelope, registered nowhere, validated by nobody. The
catalogue adds the one thing the commission asked for and the generator did not carry: ``requires_review`` -- what
a person has to decide about THIS candidate, in its own terms, item by item.

NO MODEL, NO NETWORK, NO SPEND. Every sentence is reused verbatim from a reviewed case of the same family or
recomposed by the generator's declared template over age, sex and pronoun. Measured over the AST.
"""
from __future__ import annotations

from typing import Any, Mapping

import curricular_registry as cr
import curricular_sources as cs

VERSION = "CURR5-CANDIDATES-1"
NOT_APPROVED = cs.NOT_APPROVED

#: The three kinds, and what each one is for.
SYNTHETIC_COMPOSITION = "SYNTHETIC_COMPOSITION_A_NEW_PATIENT_FROM_REVIEWED_MATERIAL"
CLINICAL_VARIANT = "CLINICAL_VARIANT_THE_SAME_PATIENT_ARRIVING_DIFFERENTLY"
ORIGINAL_PROPOSAL = "ORIGINAL_PROPOSAL_DERIVED_FROM_A_MEASURED_CURRICULAR_NEED"
KINDS = (SYNTHETIC_COMPOSITION, CLINICAL_VARIANT, ORIGINAL_PROPOSAL)

KIND_MEANING = {
    SYNTHETIC_COMPOSITION: ("A patient this repository has never had, composed from the sentences of the reviewed "
                            "cases of one family. What is new is the person and the arrival, never a clinical "
                            "claim."),
    CLINICAL_VARIANT: ("An existing bank case's own patient and own narrative, with the arrival moved inside the "
                       "envelope the family already shows. Nothing is mixed and no sentence changes, so the only "
                       "question it raises is whether the narrative still fits this arrival."),
    ORIGINAL_PROPOSAL: ("A candidate written against a need that was MEASURED, not felt: a competency this "
                        "simulator cannot offer today. The case is one of the things that need would require, and "
                        "the catalogue says which of the others are faculty decisions it cannot take."),
}

#: What a reviewer has to decide, by class. A candidate carries the items of its class and the ones its own
#: measurements added; none of them is a defect, and none of them is settled here.
REVIEW_NARRATIVE = "DOES_THE_REUSED_NARRATIVE_DESCRIBE_THIS_PATIENT"
REVIEW_ARRIVAL = "IS_THIS_ARRIVAL_A_PATIENT_THAT_CAN_EXIST"
REVIEW_CONSISTENCY = "DO_THE_NARRATIVE_AND_THE_ARRIVAL_AGREE_WHERE_THE_GATES_DO_NOT_LOOK"
REVIEW_TEACHING = "DOES_IT_TEACH_WHAT_THE_COMPETENCY_ASKS"
REVIEW_OPPORTUNITY = "SHOULD_THIS_CASE_DECLARE_AN_OBSERVATION_OPPORTUNITY"
REVIEW_PLURALITY = "IS_MORE_THAN_ONE_REASONABLE_MANAGEMENT_REALLY_OPEN"
REVIEW_ITEMS = (REVIEW_NARRATIVE, REVIEW_ARRIVAL, REVIEW_CONSISTENCY, REVIEW_TEACHING, REVIEW_OPPORTUNITY,
                REVIEW_PLURALITY)

REVIEW_MEANING = {
    REVIEW_NARRATIVE: ("Every sentence is literal from a reviewed case, and a literal sentence can still be the "
                       "wrong sentence for this person: 61 is not 46, and «his daughter» is not «she»."),
    REVIEW_ARRIVAL: ("Each number is inside the range the family's cases already show, and a combination of "
                     "in-range numbers is not automatically a patient. The envelope bounds each value, never the "
                     "set."),
    REVIEW_CONSISTENCY: ("The generator checks one finding against one arrival value -- the neurological "
                         "examination against the mental status (``TD-364``). Every other pairing is what a "
                         "clinical reviewer looks at."),
    REVIEW_TEACHING: ("Whether the encounter this case would produce lets a resident show what the competency "
                      "actually asks. The generator derives the behaviors; nobody has judged the teaching."),
    REVIEW_OPPORTUNITY: ("Declaring an observation opportunity is a faculty decision case by case "
                         "(``observation_opportunities``). Every candidate here carries a PROPOSED declaration and "
                         "no declared one."),
    REVIEW_PLURALITY: ("The commission forbids a case whose resolution depends on one predetermined sequence. The "
                       "harness runs more than one management and measures where they end; whether those "
                       "managements are the ones a resident would really consider is a clinical judgment."),
}

#: What the catalogue's cases are, in every structure that names them. Taken from the generator so there is one
#: string and not two.
SYNTHETIC_CANDIDATE = "SYNTHETIC_CANDIDATE_CASE_NOT_AUTHORIZED_FOR_RESIDENTS"


class CandidateError(ValueError):
    """A candidate that cannot be declared or built as asked."""


def _generator():
    # `TD-505`: el generador es ahora `synthetic_case_generator`, un módulo de PRODUCCIÓN. Antes esta función
    # importaba `test_synthetic_case_generation_analysis`, y por ahí la aplicación llegaba a `clinical_core` --por
    # el plano de oportunidades y por la matriz de mecanismos--, que es el defecto que `TD-446` midió y que dejó
    # esta página descableada. El módulo de análisis sigue existiendo y sigue leyendo el núcleo: lo que cambió es
    # quién importa a quién.
    import synthetic_case_generator as generator
    return generator


# == the clinical variant: one existing case, arriving differently =================================================
#: ``gi_bleed_72f`` arriving at the low end of what its own family already shows: the pressure, rate, refill,
#: lactate and haemoglobin of the OTHER case of the family, on this patient and this narrative. Every history and
#: examination sentence is this case's own, so the composition mixes nothing; the presentation goes through the
#: generator's template and comes out byte for byte identical, because age and sex do not change.
#:
#: WHY THE COMORBIDITIES ARE EMPTY, and it is a finding and not a choice. The generator's comorbidity gate accepts
#: a declared comorbidity only when a reused sentence names it LITERALLY. This family's cases declare «previous
#: peptic ulcer» and «osteoarthritis» and their histories say «I had a stomach ulcer years ago and have arthritis»
#: -- the patient's words, not the coded label -- so the gate refuses the source case's own list, verbatim, on a
#: variant of that very case. Measured, with the refusal quoted (``TD-421``). The list is therefore empty and the
#: review item below says so, because an empty list is not what this patient has.
CLINICAL_VARIANT_CONFIGURATION: dict = {
    "identifier": "variant_gi_bleed_72f_low_pressure_candidate_v1",
    "family": "gi_bleed", "anchor_case": "gi_bleed_72f", "competency": "R2-05", "training_level": 2,
    "definitive_actions": ("blood", "ppi", "consult"),
    "patient": {"age": 72, "sex": "female", "comorbidities": ()},
    "history_source": "Patient",
    # inside the envelope, measured: sbp 88-98, dbp 54-62, hr 112-124, crt 4-5, lactate 3.4-4.4, hb 6.4-6.7
    "arrival": {"sbp": 90, "dbp": 55, "hr": 122, "spo2": 96, "respiratory_rate": 26, "crt": 5,
                "temperature_c": 36.6, "glucose_mg_dl": 124, "work_of_breathing": "Normal",
                "extremities": "Cool", "mental_status": "Alert", "peripheral_perfusion": "impaired"},
    "labs": {"lactate": 4.4, "hemoglobin": 6.4, "wbc": 10.3, "creatinine": 1.3, "bun": 47, "troponin": 17},
    "body": {"weight_kg": 75, "height_m": 1.65},
    "studies": {"abg": (7.37, 33, 84), "vbg": (7.34, 40), "pocus_index": 0},
    "visual": {"shock": True},
    "narrative": {
        "presentation_from": "gi_bleed_72f",
        "history": {name: ({"case": "gi_bleed_72f", "index": 0},) for name in
                    ("chief_complaint", "medical_history", "medications", "onset", "risk_factors",
                     "allergies", "bleeding", "chest_pain", "oral_intake", "urinary_symptoms")}
                   | {"associated_symptoms": ({"case": "gi_bleed_72f", "index": 0},
                                              {"case": "gi_bleed_72f", "index": 1})},
        "examination": {name: {"case": "gi_bleed_72f"} for name in
                        ("Cardiac", "Respiratory", "Abdomen", "Neurological")},
    },
}

# == the original proposal: a candidate for a competency this simulator cannot offer ===============================
#: ``R2-01``, «Distinguish pressure, flow, and perfusion», in the one family where this repository has already run
#: and reviewed alternative managements. The need is measured by ``needs()``: R2-01 runs on the legacy engine,
#: declares no clinical context and is withheld from automatic assignment, so no resident can be placed in it.
#:
#: WHY THIS FAMILY FOR THIS COMPETENCY. Not a preference: the stage-3B whole-picture work found that in this family
#: pressure, rate and refill come apart at the transfusion, which is the distinction the competency's own title
#: names. And the history can be composed from BOTH cases here -- both narrate in the patient's voice -- which the
#: pneumonia family did not allow (``TD-363``).
ORIGINAL_PROPOSAL_CONFIGURATION: dict = {
    "identifier": "original_gi_bleed_64m_pressure_flow_perfusion_candidate_v1",
    "family": "gi_bleed", "anchor_case": "gi_bleed_57m", "competency": "R2-01", "training_level": 2,
    "definitive_actions": ("blood", "ppi", "consult"),
    "patient": {"age": 64, "sex": "male", "comorbidities": ()},
    "history_source": "Patient",
    "arrival": {"sbp": 92, "dbp": 57, "hr": 118, "spo2": 97, "respiratory_rate": 25, "crt": 5,
                "temperature_c": 36.5, "glucose_mg_dl": 122, "work_of_breathing": "Normal",
                "extremities": "Cool", "mental_status": "Alert", "peripheral_perfusion": "impaired"},
    "labs": {"lactate": 4.0, "hemoglobin": 6.5, "wbc": 10.8, "creatinine": 1.25, "bun": 45, "troponin": 16},
    "body": {"weight_kg": 88, "height_m": 1.72},
    "studies": {"abg": (7.38, 32, 88), "vbg": (7.35, 39), "pocus_index": 0},
    "visual": {"shock": True},
    "narrative": {
        "presentation_from": "gi_bleed_57m",
        "history": {
            "chief_complaint": ({"case": "gi_bleed_57m", "index": 0},),
            "associated_symptoms": ({"case": "gi_bleed_72f", "index": 0},
                                    {"case": "gi_bleed_57m", "index": 1}),
            "medical_history": ({"case": "gi_bleed_72f", "index": 0},),
            "medications": ({"case": "gi_bleed_72f", "index": 0},),
            "allergies": ({"case": "gi_bleed_57m", "index": 0},),
            "onset": ({"case": "gi_bleed_72f", "index": 0},),
            "risk_factors": ({"case": "gi_bleed_72f", "index": 0},),
            "bleeding": ({"case": "gi_bleed_72f", "index": 0},),
            "chest_pain": ({"case": "gi_bleed_57m", "index": 0},),
            "oral_intake": ({"case": "gi_bleed_57m", "index": 0},),
            "urinary_symptoms": ({"case": "gi_bleed_57m", "index": 0},),
        },
        "examination": {"Cardiac": {"case": "gi_bleed_57m"}, "Respiratory": {"case": "gi_bleed_72f"},
                        "Abdomen": {"case": "gi_bleed_57m"}, "Neurological": {"case": "gi_bleed_72f"}},
    },
}


# == the measured curricular needs =================================================================================
def needs(*, program: Mapping | None = None) -> dict:
    """What a framework cannot offer today, measured over the curriculum and the bank.

    2026-12-29 (punto 7 del mandato): el programa es ahora un **argumento**, y por omisión sigue siendo el de
    referencia, de modo que la respuesta publicada no cambia. Antes estaba escrito dentro, así que medir la
    necesidad curricular de una especialidad nueva exigía editar este módulo. Para un programa cuyas competencias
    `curriculum.CHALLENGES` no nombra --que es toda especialidad que no sea Urgencia-- la medición es honesta y
    dice lo que hay: ninguna declara contexto clínico, y por eso `and_they_are_the_legacy_engine_challenges` es
    falso. No se inventa un contexto para ninguna.

    Three different things, and none of them is a gap in anybody's knowledge:

    * competencies with **no declared clinical context**, which turn out to be exactly the three the repository
      withholds from automatic assignment because they run on the legacy engine (``LEGACY_ENGINE_CHALLENGES``);
    * families reachable from only **one** competency, or only at one training year, so a resident of another year
      never meets that physiology through a challenge;
    * competencies for which **no bank case declares an observation opportunity**, which today is all of them.
    """
    import case_assessment_bank
    import clinical_cases
    import curriculum
    program = dict(program or cr.emergency_medicine())
    codes = [item["code"] for item in program["competencies"]]
    families = sorted(clinical_cases.FAMILIES)
    by_family: dict = {name: [] for name in families}
    no_context = []
    for code in codes:
        declared = dict(curriculum.CHALLENGES.get(code) or {}).get("families")
        if declared is None:
            no_context.append(code)
            continue
        for name in declared:
            by_family.setdefault(str(name), []).append(code)
    declared_opportunities = sorted({
        code for case in case_assessment_bank.CASES.values()
        for code, said in dict(dict(case or {}).get("objectives") or {}).items()
        if code in codes and dict(said or {}).get("opportunity")})
    years = {code: dict(curriculum.CHALLENGES.get(code) or {}).get("year") for code in codes}
    return {
        "schema": "curricular_needs_v1", "version": VERSION, "program_id": program["program_id"],
        "competencies": len(codes),
        "with_no_declared_clinical_context": sorted(no_context),
        "and_they_are_the_legacy_engine_challenges": (
            sorted(no_context) == sorted(curriculum.LEGACY_ENGINE_CHALLENGES)),
        "withheld_from_automatic_assignment": sorted(curriculum.LEGACY_ENGINE_CHALLENGES),
        "why_that_matters": ("curriculum.py withholds them from the automatic assignment because they run on the "
                            "legacy PS001 engine, and says of their code that it «is kept for the migration that "
                            "would re-express their scenario on the common core». A competency no resident can be "
                            "placed in and no bank case names is a curricular need this repository already wrote "
                            "down."),
        "families": {name: {"competencies": sorted(by_family.get(name) or ()),
                            "training_years_reachable": sorted({years[code] for code in (by_family.get(name) or ())
                                                                if years.get(code) is not None}),
                            "variants_in_the_bank": len(
                                (clinical_cases.FAMILIES.get(name) or {}).get("variants") or ())}
                     for name in families},
        "families_reachable_from_one_competency_only": sorted(
            name for name in families if len(by_family.get(name) or ()) == 1),
        "families_no_competency_declares": sorted(name for name in families if not by_family.get(name)),
        "competencies_a_bank_case_declares_an_opportunity_for": declared_opportunities,
        "bank_cases": len(case_assessment_bank.CASES),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("A plan. It is what the curriculum and the bank say today; which need is worth "
                            "answering, and how, is a faculty decision."),
    }


# == the catalogue =================================================================================================
def _requires_review(kind: str, built: Mapping, configuration: Mapping) -> list:
    """What a person has to decide about THIS candidate: the items of its class, each one said in its own terms."""
    narrative = dict(built.get("synthetic") or {}).get("narrative_provenance") or {}
    cases = list(dict(narrative).get("cases_it_reuses") or ())
    items = [
        {"item": REVIEW_NARRATIVE, "why": REVIEW_MEANING[REVIEW_NARRATIVE],
         "for_this_candidate": (f"Its sentences are literal from {', '.join(cases) or 'no case'}; the patient is "
                                f"{configuration['patient']['age']} / {configuration['patient']['sex']}.")},
        {"item": REVIEW_ARRIVAL, "why": REVIEW_MEANING[REVIEW_ARRIVAL],
         "for_this_candidate": (f"Every value is inside this family's measured envelope; the combination is this "
                                f"candidate's own and nobody has looked at it as a patient.")},
        {"item": REVIEW_CONSISTENCY, "why": REVIEW_MEANING[REVIEW_CONSISTENCY], "for_this_candidate": None},
        {"item": REVIEW_TEACHING, "why": REVIEW_MEANING[REVIEW_TEACHING],
         "for_this_candidate": f"Derived for competency {configuration['competency']}."},
        {"item": REVIEW_OPPORTUNITY, "why": REVIEW_MEANING[REVIEW_OPPORTUNITY], "for_this_candidate": None},
        {"item": REVIEW_PLURALITY, "why": REVIEW_MEANING[REVIEW_PLURALITY],
         "for_this_candidate": (f"The case declares "
                                f"{', '.join(sorted(configuration['definitive_actions']))} as definitive "
                                f"interventions.")},
    ]
    if kind == CLINICAL_VARIANT:
        items.append({
            "item": REVIEW_NARRATIVE,
            "why": "A variant changes the arrival and keeps every sentence, so the question is narrow and sharp.",
            "for_this_candidate": (f"Every sentence is {configuration['anchor_case']}'s own and the presentation "
                                   f"comes out of the template unchanged. What changed is the arrival.")})
    if not list(configuration["patient"]["comorbidities"]):
        items.append({
            "item": REVIEW_CONSISTENCY,
            "why": ("This candidate declares NO comorbidity, and that is the generator's comorbidity gate, not a "
                    "clinical statement: the gate accepts a declared comorbidity only when a reused sentence names "
                    "it literally, and this family's cases name theirs in the patient's words."),
            "for_this_candidate": ("Its history still says what the patient said -- an old ulcer, arthritis, "
                                   "regular anti-inflammatory use -- while the structured list is empty. A "
                                   "reviewer decides whether that is acceptable for a development candidate "
                                   "(``TD-421``).")})
    if kind == ORIGINAL_PROPOSAL:
        items.append({
            "item": REVIEW_TEACHING,
            "why": ("An original proposal answers a measured need, and a case alone does not close it: this "
                    "competency is withheld from automatic assignment and declares no clinical context."),
            "for_this_candidate": ("Making it reachable would also need a faculty decision to declare this family "
                                   "a clinical context of the competency and a decision about the legacy engine. "
                                   "Neither is taken here, and the case does not take them by existing.")})
    return items


def build(kind: str, *, program: Mapping | None = None) -> dict:
    """One candidate, built by the previous cycle's generator and wrapped with what it needs reviewed.

    Nothing is registered: the generator's own ``nothing_was_registered`` is carried with each candidate, so the
    claim is measured here and not repeated from a document.
    """
    generator = _generator()
    configurations = {SYNTHETIC_COMPOSITION: generator.CANDIDATE_CONFIGURATION,
                      CLINICAL_VARIANT: CLINICAL_VARIANT_CONFIGURATION,
                      ORIGINAL_PROPOSAL: ORIGINAL_PROPOSAL_CONFIGURATION}
    if str(kind) not in configurations:
        raise CandidateError(f"{kind!r} is not one of the three kinds of candidate")
    configuration = configurations[str(kind)]
    program = dict(program or cr.emergency_medicine())
    case = generator.build_case(configuration, program=program)
    return {
        "schema": "curricular_candidate_v1", "version": VERSION,
        "kind": str(kind), "kind_meaning": KIND_MEANING[str(kind)],
        "identifier": case["id"], "family": configuration["family"],
        "competency": configuration["competency"], "training_level": configuration["training_level"],
        "anchor_case": configuration["anchor_case"],
        "case": case,
        "digest": generator.case_digest(case),
        "narrative": generator.narrative(configuration),
        "initial_physiology": generator.initial_physiology(configuration),
        "coherence": generator.coherence(configuration),
        "opportunities": generator.opportunities(configuration, program=program),
        "registration": generator.nothing_was_registered(case),
        "requires_review": _requires_review(str(kind), case, configuration),
        "state": SYNTHETIC_CANDIDATE,
        "reviewed_by_anybody": False, "clinically_validated": False, "usable_with_residents": False,
        "approval": NOT_APPROVED,
    }


def catalogue(*, program: Mapping | None = None) -> dict:
    """Every candidate this repository holds, with its kind, its need and what it needs reviewed."""
    program = dict(program or cr.emergency_medicine())
    built = {kind: build(kind, program=program) for kind in KINDS}
    return {
        "schema": "curricular_candidate_catalogue_v1", "version": VERSION,
        "kinds": list(KINDS), "kind_meaning": dict(KIND_MEANING),
        "review_items": list(REVIEW_ITEMS), "review_meaning": dict(REVIEW_MEANING),
        "candidates": [{"kind": kind, "identifier": item["identifier"], "family": item["family"],
                        "competency": item["competency"], "digest": item["digest"]["digest"],
                        "narrative_elements": item["narrative"]["elements_total"],
                        "reused_verbatim": item["narrative"]["reused_verbatim"],
                        "cases_it_reuses": item["narrative"]["cases_it_reuses"],
                        "registered_anywhere": item["registration"]["registered_anywhere"],
                        "requires_review": len(item["requires_review"])}
                       for kind, item in built.items()],
        "built": built,
        "none_is_registered": not any(item["registration"]["registered_anywhere"] for item in built.values()),
        "none_is_reviewed": not any(item["reviewed_by_anybody"] for item in built.values()),
        "approval": NOT_APPROVED,
        "what_this_is_not": ("An approved case, a reviewed case or a case any resident can reach. Each one says of "
                            "itself that it is a synthetic candidate, none is in the bank and "
                            "``clinical_cases.variant_by_id`` raises for every identifier here."),
    }


# == 4 · la ruta que empieza por la competencia ====================================================================
#: *[2026-12-29, punto 7 del mandato: «Continúa desarrollando la generación de casos a partir de competencias.
#: Vincula ese proceso con la matriz de capacidades fisiológicas para identificar qué casos pueden construirse con
#: los mecanismos existentes y cuáles necesitan capacidades nuevas.»]*
#:
#: QUÉ AÑADE, y por qué no estaba. Las tres clases de candidato de arriba empiezan por una **configuración**: cada
#: una trae su familia, su paciente y su competencia escritas. Eso sirve para los candidatos que este repositorio ya
#: tiene, y no sirve para lo que el punto 7 pide, que es empezar por la **competencia** --de cualquier especialidad
#: declarada-- y llegar a la especificación del caso que la ejercitaría. `curricular_program.propose` ya arma esa
#: especificación y se detiene; lo que le faltaba es la mitad fisiológica: **si el simulador de verdad mueve lo que
#: esa competencia necesita observar**. Sin esa mitad, una especificación puede estar completa y describir un caso
#: en el que el razonamiento que la competencia pide no deja evidencia de haber ocurrido.
#:
#: CÓMO ENTRA LA MEDICIÓN, y es la misma regla que `physiology_capability`: **se inyecta**. Importar aquí el arnés
#: que recorre el núcleo volvería a abrir el camino que `TD-446` cerró, y por el que esta página quedó descableada
#: (ver `_generator`). Sin medición entregada el veredicto es `NOT_MEASURED` y la propuesta **no queda lista**.
READY = "READY_TO_BE_WRITTEN_WITH_THE_MECHANISMS_THAT_EXIST"
NOT_READY = "NOT_READY_AND_WHAT_IS_MISSING_IS_NAMED"

#: Lo que puede faltar, nombrado por separado para que nadie lea un hueco curricular como un hueco de fisiología.
MISSING_A_DECLARATION = "NOBODY_DECLARED_WHAT_THIS_COMPETENCY_NEEDS_TO_MOVE"
MISSING_A_MECHANISM = "A_PHYSIOLOGICAL_CAPABILITY_THIS_FAMILY_DOES_NOT_HAVE"
MISSING_A_MEASUREMENT = "NO_MEASUREMENT_OF_WHAT_THIS_FAMILY_MOVES_WAS_SUPPLIED"
MISSING_PLURALITY = "MORE_THAN_ONE_REASONABLE_MANAGEMENT_IS_NOT_DEMONSTRATED_IN_THIS_FAMILY"
WHAT_CAN_BE_MISSING = (MISSING_A_DECLARATION, MISSING_A_MECHANISM, MISSING_A_MEASUREMENT, MISSING_PLURALITY)

MISSING_MEANING = {
    MISSING_A_DECLARATION: ("Falta una declaración curricular, no un mecanismo: nadie ha dicho qué tendría que "
                            "moverse para que esta competencia pueda ejercitarse. La pone una persona con el "
                            "documento oficial delante."),
    MISSING_A_MECHANISM: ("Falta capacidad fisiológica: en esta familia ningún escritor certificado mueve algo que "
                          "la competencia necesita observar. Es una entrada del roadmap, y nombra la necesidad sin "
                          "elegir cómo se cubre."),
    MISSING_A_MEASUREMENT: ("No se entregó la medición de qué mueve esta familia, así que no hay veredicto. Esta "
                            "capa no la inventa y no importa el arnés que la produce."),
    MISSING_PLURALITY: ("Falta trabajo de desarrollo: en esta familia no se ha corrido ni revisado más de una "
                        "trayectoria de manejo, así que la pluralidad que el encargo exige no está demostrada."),
}


#: Por que una propuesta no se produce cuando falta el mecanismo. Es la regla dura del circuito de diseno, aplicada
#: tambien en la ruta que empieza por la competencia, para que las dos se nieguen en el mismo sitio.
SPECIFICATION_WITHHELD = ("no se propone un caso sobre una capacidad fisiologica que no existe: en esta familia "
                          "ningun escritor certificado mueve lo que la competencia necesita observar, asi que la "
                          "necesidad entra en el roadmap fisiologico y la especificacion no se produce")


def from_competency(program: Mapping, competency_code: str, *, family: str, training_level: Any = None,
                    moves: Any = None, published: Mapping | None = None,
                    alternatives_demonstrated: bool | None = None) -> dict:
    """La especificación del caso que ejercitaría ESTA competencia, con su mitad fisiológica y lo que falta.

    Falla cerrado en tres sitios, y ninguno es un aviso: sin la decisión docente de alcance de uso y el documento
    verificado no se construye nada (``NotAuthorized``); sin requisito declarado la propuesta no queda lista; y sin
    la medición de qué mueve la familia tampoco. **No escribe ningún caso, no toca el banco y no declara ninguna
    oportunidad.**
    """
    from curricular_chain import physiology_capability as pc
    generator = _generator()
    program = generator._require_authorized(dict(program or cr.emergency_medicine()))
    import curricular_program as cp
    requirement = pc.required_observables(program, competency_code, published=published)
    said = pc.verdict(requirement, moves=moves, family=family)
    missing = []
    if said["verdict"] == pc.NOT_DECLARED:
        missing.append(MISSING_A_DECLARATION)
    elif said["verdict"] == pc.NOT_MEASURED:
        missing.append(MISSING_A_MEASUREMENT)
    elif said["verdict"] == pc.NEEDS_CAPABILITY:
        missing.append(MISSING_A_MECHANISM)
    if alternatives_demonstrated is not True:
        missing.append(MISSING_PLURALITY)
    # 2026-12-29: la especificacion **no se produce** cuando en esa familia nadie mueve lo que la competencia
    # necesita observar. Antes se proponia igual y se marcaba `NOT_READY`, y una propuesta de caso sobre una
    # capacidad que no existe es justo lo que el encargo prohibe. El veredicto se calcula primero y `cp.propose`
    # ni llega a llamarse. El estado y lo que falta **no cambian**: lo que cambia es que no queda un diseno.
    withheld = MISSING_A_MECHANISM in missing
    specification = None if withheld else cp.propose(program, competency_code,
                                                     training_level=training_level, family=family)
    return {
        "schema": "curricular_case_from_competency_v1", "version": VERSION,
        "program_id": program.get("program_id"), "document_state": program.get("document_state"),
        "competency": competency_code, "family": family, "training_level": training_level,
        "specification": specification,
        "specification_withheld_because": SPECIFICATION_WITHHELD if withheld else None,
        "physiology": {**said, "meaning_of_the_source": requirement.get("meaning")},
        "roadmap_entry": pc.roadmap_entry(said),
        "state": READY if not missing else NOT_READY,
        "missing": tuple(missing),
        "missing_meaning": {name: MISSING_MEANING[name] for name in missing},
        "alternative_trajectories_demonstrated": bool(alternatives_demonstrated),
        "written": False, "registered_anywhere": False, "reviewed_by_anybody": False,
        "usable_with_residents": False, "approval": NOT_APPROVED,
        "what_this_is_not": ("Una especificación, no un caso. Nada se escribió, nada se registró, ninguna "
                            "oportunidad se declaró y `READY` sólo dice que podría escribirse con lo que existe: "
                            "si vale la pena escribirlo, y si lo que se mueve es clínicamente correcto, lo decide "
                            "una persona."),
    }
