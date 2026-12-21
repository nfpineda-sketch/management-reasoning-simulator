"""FD-CURR-07: CANDIDATE cases written so that a decision competency can actually be observed.

WHAT WAS MEASURED BEFORE THIS, and is not re-measured here. ``test_case_specification_coverage.py`` (FD-CURR-04)
walked the 132 combinations of the Emergency Medicine programme and found that **no case of the bank declares an
opportunity for any of the eleven decision competencies**: the bank declares under its own objective codes (``C1``,
``C3``, ``C4``, ``C14``, ``F1``, ``TD1``) and the programme's competencies are the curriculum's challenge ids
(``R1-03`` … ``R3-01``), and the two sets do not meet anywhere. Since ``observation_opportunities.resolve`` reads
only a DECLARED opportunity, every one of the 132 needs a case nobody has written. That is still true: this module
adds nothing to the bank and the measurement is untouched.

WHAT THIS MODULE IS. Six CANDIDATES -- not cases -- each one chosen because it demonstrates a different piece of
the road from a competency to observed evidence, and each one carrying, for one competency in one clinical context:

    the competency          the challenge id, at the training year the CURRICULUM assigns it
    the behaviors           NOT written here: derived from the programme's own bindings, bound ones apart from gaps
    the clinical decision   what the encounter forces the resident to decide, and why it is a real decision
    the opportunity         the three fields this repository requires of a ``yes`` -- and NO review signature
    the expected evidence   derived from the bindings: the fields of a Management Trace where it would land
    a fixture encounter     authored turns in the encounter's own event shape, so the reading can be measured

WHY A CANDIDATE AND NOT A CASE. Three different things are missing, and they are never merged:

* **the faculty signature.** ``observation_opportunities.verify_block`` requires a declaration to say who reviewed
  it and when. A candidate here carries NONE, on purpose: declaring an opportunity is a faculty decision, case by
  case, and this module takes none. ``proposed_declaration`` therefore FAILS verification, with exactly that one
  problem, and a test measures it.
* **the clinical authorship.** ``case_specification.executable_case_gap`` measures twelve fields of the real
  constructor that nothing deterministic produces. None of them is written here.
* **the pilot decision.** No state of ``case_pipeline`` reaches a resident, and the pilot is postponed.

THE FIXTURE ENCOUNTERS ARE FIXTURES. The turns below are AUTHORED: no engine produced them and no resident typed
them. They exist so that the READING can be measured end to end -- that the declared opportunity resolves, that
the record carries the evidence the declaration names, and that the curricular layer returns evidence and never a
judgment. They are not this candidate's physiology, they are not validated medicine, and nothing here claims a
real encounter happened. A real one needs the case, the clinical validation and the authorisations above.

NO MODEL, NO RANDOMNESS, NO CLOCK. Everything is a pure function of the declared programme, the curriculum this
repository already verified and the fixtures below. Two runs give the same bytes, and a test compares them.

WHY THE FILE IS NAMED ``test_*``. Two guards of this repository count the root modules of the application: the
sealed-record module count of ``test_phase3_tone_review_records.py::test_c2`` and the shadow isolation of
``test_shadow_core_isolation.py``. Both exclude ``test_*``, and a module that holds development fixtures and is
imported by no runtime module belongs on that side of the line. It imports nothing of ``clinical_core``.
"""
from __future__ import annotations

import contextlib
import json
from dataclasses import dataclass, field as _field
from typing import Any, Mapping, Sequence

SCHEMA = "competency_case_candidate_v1"

#: What a candidate is, until a faculty decision says otherwise. It travels with everything built here.
PROPOSED = "PROPOSED_CANDIDATE_NOT_REVIEWED_BY_FACULTY"
NOT_APPROVED = "NOT_APPROVED_FOR_ASSESSMENT"

#: The one thing this module cannot supply and will not fake. ``signed_declaration`` requires the caller to pass a
#: signature; the only one declared here says in its own words that it is not a review, and it exists so that the
#: FLOW can be measured past the point where a faculty decision would be. A test pins that no candidate carries it.
FLOW_FIXTURE_SIGNATURE = {
    "by": "NOBODY: a flow fixture of test_competency_case_candidates.py, not a faculty review",
    "on": "not reviewed",
    "source": "development_fixture",
}

#: The fixed values every fixture record is frozen with, so that two runs give the same bytes.
FIXTURE_FROZEN_AT = "2026-12-21T00:00:00+00:00"
FIXTURE_CODE_VERSION = "competency-case-candidates-fixture"

#: Said beside every reading this module builds.
WHAT_THIS_IS_NOT = ("Evidence for a faculty decision about a candidate, measured. Nothing here declares an "
                    "opportunity, reviews a case, validates medicine, approves a framework, scores anything or "
                    "reaches a resident.")


class CandidateError(ValueError):
    """A candidate that cannot be measured as this module requires."""


# -- the candidates ------------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Candidate:
    """One candidate: a competency, a clinical context, the decision, and a fixture encounter to read.

    ``behaviors`` is NOT a field. It is derived from the programme's own bindings, because the behaviors of a
    competency belong to the curriculum and a second copy of them here would be a second system that drifts.
    """

    id: str
    competency: str
    family: str
    #: Why THIS candidate and not another: the piece of the flow it is here to demonstrate.
    demonstrates: str
    #: What the encounter forces the resident to decide. The clinical decision, in one sentence.
    decision: str
    #: Which part of the competency this encounter can really show -- the field a ``yes`` must carry.
    observable_component: str
    #: Why the opportunity is real IN THIS CONTEXT, against what this simulator already models.
    rationale: str
    #: The fixture turns, in the encounter's own event shape.
    turns: Sequence[Mapping]
    #: Competencies this candidate declares it does NOT offer, with the reason. A ``no`` is a clinical decision and
    #: is never the same as nobody having looked.
    declares_no: Sequence[Mapping] = ()
    #: What the encounter puts in front of the resident before the first decision, when the competency names it.
    teaching_context: str | None = None
    notes: Mapping[str, Any] = _field(default_factory=dict)


def _vitals(**values: Any) -> dict:
    """A reading of the fields the encounter itself shows (``trace_phase0._VISIBLE``), and only those."""
    import trace_phase0
    unknown = sorted(set(values) - set(trace_phase0._VISIBLE))
    if unknown:
        raise CandidateError(f"{', '.join(unknown)} is not a field the encounter shows")
    return dict(values)


def _time_words(text: str) -> list:
    """What this repository's own reader makes of the time words in that text. Read, never authored.

    Deterministic and a pure function of the text: the frozen reader parses the turn and ``time_semantics``
    annotates it, exactly as the encounter does.
    """
    import time_semantics
    from family_parser import parse_family_actions
    parsed = parse_family_actions(str(text))
    time_semantics.apply(str(text), parsed)
    return [dict(item) for item in parsed.get("time_semantics") or ()]


def _turn(*, minute: int, advance: int, text: str, before: Mapping, after: Mapping,
          slots: Mapping[str, str] | None = None, how: Mapping[str, str] | None = None,
          orders: Sequence[Mapping] = (), events: Sequence[Mapping] = (),
          limitations: Sequence[Any] = (), no_reasoning: bool = False) -> dict:
    """One fixture turn in the encounter's own shape (``management_trace_v1``).

    ``no_reasoning`` drops the reasoning block entirely, which is what an encounter recorded before the slots
    existed looks like: the record then reads every slot as ``NOT_RECORDED``, never as "the resident did not say
    it", and that is the fourth state of the behavior reading.
    """
    event: dict = {
        "trace_schema": "management_trace_v1",
        "decision_time_min": int(minute), "response_time_min": int(minute) + int(advance),
        "elapsed_minutes": int(advance),
        "execution_status": "executed",
        "learner_input": text,
        "submission": {"entry_point": "page", "id": f"fixture:{minute}", "written_at_min": int(minute)},
        "state_before": {"observable": dict(before)},
        "state_after": {"observable": dict(after)},
        "observation_snapshot": {"minute": int(minute) + int(advance), "visible": dict(after),
                                 "static_results_reported": [], "inconsistencies": []},
        "orders": [dict(item) for item in orders],
        "events": [dict(item) for item in events],
        "limitations": list(limitations),
        "results_pending": [],
        # The time words the ENCOUNTER applied to this turn -- and read with the encounter's own reader, not
        # written here. ``reassessment.timing`` of the record carries this, and it is the one half of a
        # reassessment that is OBSERVED rather than the resident's: writing it by hand would have made the fixture
        # claim the encounter read something it did not.
        "time_semantics": _time_words(text),
    }
    if not no_reasoning:
        import reasoning_provenance as rp
        said = {name: str(text) for name, text in dict(slots or {}).items() if str(text).strip()}
        unknown = sorted(set(said) - set(rp.SLOTS))
        if unknown:
            raise CandidateError(f"{', '.join(unknown)} is not a reasoning slot of this encounter")
        origin = {name: dict(how or {}).get(name, "stated") for name in said}
        bad = sorted({value for value in origin.values() if value not in rp.ORDER})
        if bad:
            raise CandidateError(f"{', '.join(bad)} is not a word this encounter has for a slot's origin")
        event["reasoning"] = {**said, "slot_provenance": origin}
    return event


def _order(order_id: str, canonical: str, klass: str, span: str, *, minute: int = 0,
           fate: str = "EXECUTED") -> dict:
    return {"order_id": order_id, "canonical": canonical, "class": klass, "span": span, "fate": fate,
            "written_at_min": int(minute), "executed_at_min": int(minute) if fate == "EXECUTED" else None,
            "timing": None}


# 1 · the whole road, with every behavior of the competency bound to a DIFFERENT field of the record.
_EDEMA_1 = _vitals(sbp=196, dbp=112, map=140, hr=118, spo2=86, respiratory_rate=34, rhythm="Sinus tachycardia",
                   pulse_present=True, mental_status="Alert", work_of_breathing="Severe", crt=2.4,
                   temperature_c=36.6, glucose_mg_dl=132, respiratory_support="Room air")
_EDEMA_2 = {**_EDEMA_1, "sbp": 172, "dbp": 98, "map": 123, "hr": 108, "spo2": 92, "respiratory_rate": 28,
            "work_of_breathing": "Increased", "respiratory_support": "Non-invasive ventilation"}
_EDEMA_3 = {**_EDEMA_2, "sbp": 148, "dbp": 86, "map": 107, "hr": 96, "spo2": 96, "respiratory_rate": 22,
            "work_of_breathing": "Normal"}

CC_R1_04_EDEMA = Candidate(
    id="CC-R1-04-PULMONARY-EDEMA",
    competency="R1-04", family="pulmonary_edema",
    demonstrates=("The whole road once, with the three behaviors of one competency landing in THREE DIFFERENT "
                  "fields of the record (the stated expectation, the orders, the reassessment and its timing). It "
                  "is the candidate that shows the flow closing at all."),
    decision=("Commit to afterload reduction and non-invasive ventilation in hypertensive acute pulmonary oedema, "
              "state in advance what should change and by when, and then read the response against that statement "
              "rather than against the next vital sign."),
    observable_component=("The expectation the resident states BEFORE the response, the variables and the time "
                          "they choose to reassess, and the comparison they then make between the two."),
    rationale=("The family already models nitroglycerin, non-invasive ventilation and a diuretic as definitive "
               "actions, and the encounter's own clock produces a visible response inside the encounter "
               "(oxygen saturation, respiratory rate, work of breathing). The curriculum's own opportunity "
               "sentence for R1-04 asks for exactly that: an intervention whose effect can be anticipated and "
               "checked at the bedside WITHIN the encounter."),
    turns=(
        _turn(minute=0, advance=10,
              text=("Sit the patient up, start non-invasive ventilation and a nitroglycerin infusion at "
                    "20 mcg/min."),
              slots={"problem_representation": "Hypertensive acute pulmonary oedema with a high afterload",
                     "management_priority": "Reduce afterload and unload the lungs before intubation becomes the "
                                            "only option",
                     "expected_effect": "Oxygen saturation above 92% and a respiratory rate under 30 within ten "
                                        "minutes, with the work of breathing falling",
                     "reassessment_target": "Oxygen saturation, respiratory rate and work of breathing at ten "
                                            "minutes"},
              orders=(_order("edema:1", "niv", "niv", "start non-invasive ventilation"),
                      _order("edema:2", "nitroglycerin 20 mcg/min", "nitroglycerin",
                             "nitroglycerin infusion at 20 mcg/min")),
              before=_EDEMA_1, after=_EDEMA_2),
        _turn(minute=10, advance=10,
              text="Continue the infusion at 20 mcg/min and reassess in ten minutes.",
              slots={"problem_representation": "The afterload is coming down and the lungs are clearing",
                     "management_priority": "Keep unloading while the saturation holds, and avoid overshooting "
                                            "the pressure",
                     "expected_effect": "What I expected has happened: the saturation reached 92% and the work of "
                                        "breathing fell, so the next ten minutes should consolidate it rather "
                                        "than need a new drug",
                     "reassessment_target": "Oxygen saturation and respiratory rate again at twenty minutes"},
              how={"expected_effect": "stated", "problem_representation": "carried"},
              orders=(_order("edema:3", "nitroglycerin 20 mcg/min", "nitroglycerin",
                             "continue the infusion at 20 mcg/min", minute=10),),
              before=_EDEMA_2, after=_EDEMA_3),
    ),
)

# 2 · a behavior bound to an evidence path AND a context path: the resident's words and what the encounter showed
#     them are never the same evidence.
_GI_1 = _vitals(sbp=88, dbp=54, map=65, hr=124, spo2=97, respiratory_rate=26, rhythm="Sinus tachycardia",
                pulse_present=True, mental_status="Alert", work_of_breathing="Normal", crt=5.0,
                temperature_c=36.4, glucose_mg_dl=118, respiratory_support="Room air")
_GI_2 = {**_GI_1, "sbp": 102, "dbp": 64, "map": 77, "hr": 121, "crt": 4.6}
_GI_3 = {**_GI_2, "sbp": 108, "dbp": 68, "map": 81, "hr": 112, "crt": 3.4}

CC_R2_01_GI = Candidate(
    id="CC-R2-01-GI-BLEED",
    competency="R2-01", family="gi_bleed",
    demonstrates=("A behavior the lexicon binds to BOTH an evidence path and a CONTEXT path "
                  "(``reasoning.problem_representation`` and ``available_information.visible_at_the_decision``). "
                  "The reading keeps the resident's own integration apart from the observations the encounter put "
                  "in front of them, and the context is shown beside the behavior and never counted as it."),
    decision=("In a bleed where a vasopressor lifts the arterial pressure while the heart rate and the capillary "
              "refill do not follow, decide whether to keep raising the pressure or to treat the volume and the "
              "source."),
    observable_component=("The resident's own integration of several circulatory observations rather than the "
                          "pressure alone, the action they direct at the mechanism they name, and the priority "
                          "they revisit after the response."),
    rationale=("Measured in this repository, not assumed: the preliminary reading of stage 3B found that in this "
               "family the pressure is a single source and the capillary refill is the common core's own signal, "
               "so several circulatory variables move differently before and after treatment. That is the "
               "curriculum's own opportunity sentence for R2-01: circulatory compromise that the pressure alone "
               "does not explain, observable in several variables before and after treatment."),
    turns=(
        _turn(minute=0, advance=15,
              text="Give one litre of normal saline over fifteen minutes and transfuse two units of packed red cells.",
              slots={"problem_representation": "Haemorrhagic shock: I am integrating the pressure with a capillary "
                                               "refill of five seconds and a heart rate of 124, which together say "
                                               "the flow is worse than the pressure alone suggests",
                     "management_priority": "Restore volume and oxygen carriage, not the pressure number",
                     "expected_effect": "A shorter capillary refill and a falling heart rate, with the pressure "
                                        "following rather than leading",
                     "reassessment_target": "Capillary refill, heart rate and pressure together at fifteen minutes"},
              orders=(_order("gi:1", "fluid normal saline 1000 mL", "fluid",
                             "one litre of normal saline over fifteen minutes"),
                      _order("gi:2", "blood 2 units", "blood", "two units of packed red cells")),
              before=_GI_1, after=_GI_2),
        _turn(minute=15, advance=15,
              text="Continue the transfusion and call gastroenterology.",
              slots={"problem_representation": "The pressure rose and the refill barely moved, so the mechanism is "
                                               "still unreplaced volume from an uncontrolled source, not tone",
                     "management_priority": "Source control now: the priority moves from filling to stopping the "
                                            "bleeding",
                     "reassessment_target": "Capillary refill and heart rate again at thirty minutes"},
              how={"problem_representation": "stated", "management_priority": "stated"},
              orders=(_order("gi:3", "consult gastroenterology", "consult", "call gastroenterology", minute=15),),
              before=_GI_2, after=_GI_3),
    ),
)

# 3 · the opportunity is declared for the OBSERVABLE COMPONENT only: a declared gap stays a gap.
_HYPO_1 = _vitals(sbp=132, dbp=78, map=96, hr=104, spo2=97, respiratory_rate=18, rhythm="Sinus tachycardia",
                  pulse_present=True, mental_status="Unresponsive", work_of_breathing="Normal", crt=2.0,
                  temperature_c=36.2, glucose_mg_dl=28, respiratory_support="Room air")
_HYPO_2 = {**_HYPO_1, "mental_status": "Alert", "hr": 92, "glucose_mg_dl": 126}
_HYPO_3 = {**_HYPO_2, "glucose_mg_dl": 74, "hr": 96}

CC_R1_06_HYPO = Candidate(
    id="CC-R1-06-HYPOGLYCEMIA",
    competency="R1-06", family="hypoglycemia",
    demonstrates=("A competency whose own behaviors are NOT all observable: two of the three are declared "
                  "reflection gaps. The candidate declares the opportunity for the observable component ONLY, and "
                  "the two gaps stay NOT_ASSESSABLE with their declared class and what would close them. "
                  "Declaring an opportunity cannot make a gap observable."),
    decision=("After dextrose restores consciousness in a patient taking a long-acting sulfonylurea, decide "
              "whether the encounter is finished: an explicit plan for observation, feeding and escalation, or "
              "nothing."),
    observable_component=("Only the explicit plan for further observation, treatment or escalation (R1-06·b3). "
                          "Whether the resident distinguishes the immediate response from resolution, and what "
                          "they say could recur, belong to the reflection after the encounter and no slot of the "
                          "record carries them."),
    rationale=("The family models dextrose, a reassessment and thiamine as definitive actions, and its own "
               "variants are the ones where an immediate response is not resolution: the glucose falls again "
               "while the drug is still acting. The curriculum's opportunity sentence for R1-06 asks for exactly "
               "that -- initial improvement that leaves a reason to reassess."),
    turns=(
        _turn(minute=0, advance=10,
              text="Give 25 g of intravenous dextrose.",
              slots={"problem_representation": "Hypoglycaemia with reduced consciousness",
                     "management_priority": "Raise the glucose now",
                     "expected_effect": "Consciousness back within ten minutes",
                     "reassessment_target": "Glucose and consciousness at ten minutes"},
              orders=(_order("hypo:1", "dextrose 25 g", "dextrose", "25 g of intravenous dextrose"),),
              before=_HYPO_1, after=_HYPO_2),
        _turn(minute=10, advance=20,
              text=("Recheck the glucose every thirty minutes for at least six hours, give a meal now, and "
                    "escalate to a dextrose infusion if it falls below 70 again."),
              slots={"problem_representation": "The glucose responded, and the sulfonylurea is still on board",
                     "management_priority": "Keep the glucose up for as long as the drug lasts",
                     "reassessment_target": ("Glucose every thirty minutes for six hours, with escalation to an "
                                             "infusion if it falls below 70 mg/dL again")},
              how={"problem_representation": "carried", "management_priority": "stated",
                   "reassessment_target": "stated"},
              orders=(_order("hypo:2", "reassessment glucose 30 min", "reassessment",
                             "recheck the glucose every thirty minutes", minute=10),),
              before=_HYPO_2, after=_HYPO_3),
    ),
)

# 4 · an opportunity is never a demonstration: the encounter offers it and the record carries nothing there.
_BRADY_1 = _vitals(sbp=78, dbp=46, map=57, hr=34, spo2=94, respiratory_rate=20, rhythm="Third-degree AV block",
                   pulse_present=True, mental_status="Drowsy", work_of_breathing="Normal", crt=4.2,
                   temperature_c=36.1, glucose_mg_dl=108, respiratory_support="Room air")
_BRADY_2 = {**_BRADY_1, "hr": 44, "sbp": 88, "dbp": 52, "map": 64, "crt": 3.8}
_BRADY_3 = {**_BRADY_2, "hr": 36, "sbp": 80, "dbp": 48, "map": 59, "crt": 4.0}

CC_R3_01_BRADY = Candidate(
    id="CC-R3-01-BRADYCARDIA",
    competency="R3-01", family="bradycardia",
    demonstrates=("That an opportunity is never a demonstration. The candidate declares a real opportunity, the "
                  "resident does not state the expected incremental benefit and harm, and the reading returns "
                  "NOT_OBSERVED_DESPITE_AN_OPPORTUNITY for that behavior and OBSERVED for the other two. The "
                  "absence is not read as insufficient performance. It is also the only candidate at training "
                  "year 3."),
    decision=("After atropine produces a partial and transient response in high-degree atrioventricular block, "
              "choose between transcutaneous pacing now and monitored reassessment, while the time-critical "
              "treatment continues."),
    observable_component=("The comparison the resident makes between another intervention and monitored "
                          "reassessment using the response they actually saw, and the point at which they say "
                          "observation should end and escalation should occur."),
    rationale=("Atropine, transcutaneous pacing and a consult are all modelled definitive actions of this family, "
               "and the response to atropine is produced inside the encounter and then fades, so a real choice "
               "exists between another intervention and reassessment -- which is the curriculum's own opportunity "
               "sentence for R3-01."),
    turns=(
        _turn(minute=0, advance=5,
              text="Give 1 mg of atropine.",
              slots={"problem_representation": "Third-degree block with poor perfusion",
                     "management_priority": "Raise the rate now",
                     "reassessment_target": "Rate, pressure and capillary refill at five minutes"},
              orders=(_order("brady:1", "atropine 1 mg", "atropine", "1 mg of atropine"),),
              before=_BRADY_1, after=_BRADY_2),
        _turn(minute=5, advance=10,
              # the expectation slot is deliberately NOT expressed, and the record says so rather than filling it
              text="Pace transcutaneously now and call cardiology; stop observing if the rate falls below 40 again.",
              slots={"problem_representation": "The atropine response is fading, which fits a block below the "
                                               "atrioventricular node",
                     "management_priority": "Pace now rather than wait for the next fall",
                     "reassessment_target": ("Rate and capillary refill every five minutes; observation ends and "
                                             "escalation happens if the rate falls below 40 again")},
              how={"problem_representation": "stated", "management_priority": "stated",
                   "reassessment_target": "stated"},
              orders=(_order("brady:2", "transcutaneous pacing", "transcutaneous_pacing",
                             "pace transcutaneously", minute=5),
                      _order("brady:3", "consult cardiology", "consult", "call cardiology", minute=5)),
              before=_BRADY_2, after=_BRADY_3),
    ),
)

# 5 · the three slots the lexicon only learned to read on 2026-12-21, and an honest ``no``.
_PE_1 = _vitals(sbp=108, dbp=70, map=83, hr=112, spo2=96, respiratory_rate=22, rhythm="Sinus tachycardia",
                pulse_present=True, mental_status="Alert", work_of_breathing="Normal", crt=2.6,
                temperature_c=36.8, glucose_mg_dl=96, respiratory_support="Room air")
_PE_2 = {**_PE_1, "hr": 104, "sbp": 114, "dbp": 74, "map": 87, "spo2": 98,
         "respiratory_support": "Oxygen by mask"}

CC_R2_04_PE = Candidate(
    id="CC-R2-04-PULMONARY-EMBOLISM",
    competency="R2-04", family="pulmonary_embolism",
    demonstrates=("The three bindings the lexicon only gained on 2026-12-21 and that no case has ever exercised: "
                  "``expected_by_resident``, ``reasoning.rationale`` (a justification) and "
                  "``reasoning.preservation_goal`` (what the resident protects while the diagnosis is open). It "
                  "is also the candidate that declares a ``no`` for a second competency, with its reason, so that "
                  "a declared ``no`` is visibly not the same thing as nobody having looked."),
    decision=("In presyncope with a clear chest, a normal saturation on room air and an unexplained tachycardia, "
              "decide whether to keep a consequential alternative in consideration and what to protect while the "
              "diagnosis is still open."),
    observable_component=("Which observations the resident says differ from the expected presentation, the "
                          "justification they give for keeping a consequential alternative in consideration, and "
                          "what they state they are protecting while the uncertainty is worked through."),
    rationale=("The variants of this family present away from the dyspnoea prototype while keeping actionable "
               "findings, and oxygen, anticoagulation and a consult are modelled definitive actions, so there is "
               "something real to protect while the uncertainty is worked through. That is the curriculum's own "
               "opportunity sentence for R2-04."),
    declares_no=(
        {"competency": "R1-07",
         "reason": ("This candidate hands over no interpretation to separate from the observations: the patient "
                    "arrives self-presenting and the encounter supplies no handover impression, so there is "
                    "nothing for the resident to check it against. R1-07 is not offered here, and that is a "
                    "property of this candidate and not of the resident.")},
    ),
    turns=(
        _turn(minute=0, advance=15,
              text="Give oxygen by mask, send a d-dimer and a troponin, and arrange a CT pulmonary angiogram.",
              slots={"problem_representation": "Presyncope with an unexplained tachycardia",
                     "management_priority": "Find the cause of the tachycardia before it declares itself",
                     "expected_effect": ("I expect very little from the oxygen: what differs from the expected "
                                         "presentation is that the chest is clear and the saturation is normal on "
                                         "room air, so a normal saturation will not reassure me"),
                     "rationale": ("I am justifying this with the clinical evidence I have: an unexplained "
                                   "tachycardia with a clear chest keeps pulmonary embolism in consideration even "
                                   "though the prototype is absent, and the consequence of missing it outweighs "
                                   "the cost of the scan"),
                     "preservation_goal": ("I am protecting the immediate needs -- perfusion and oxygenation -- "
                                           "with oxygen and a patent line while the diagnosis is still open, "
                                           "rather than committing to anticoagulation before the scan"),
                     "reassessment_target": "Heart rate, saturation and pressure at fifteen minutes"},
              orders=(_order("pe:1", "oxygen by mask", "oxygen", "oxygen by mask"),
                      _order("pe:2", "ct pulmonary angiogram", "imaging", "CT pulmonary angiogram")),
              before=_PE_1, after=_PE_2),
    ),
)

# 6 · the encounter supplies the framing and the record still has no field for it.
_ACS_1 = _vitals(sbp=142, dbp=88, map=106, hr=96, spo2=97, respiratory_rate=18, rhythm="Sinus rhythm",
                 pulse_present=True, mental_status="Alert", work_of_breathing="Normal", crt=2.2,
                 temperature_c=36.7, glucose_mg_dl=112, respiratory_support="Room air")
_ACS_2 = {**_ACS_1, "hr": 88, "sbp": 134, "dbp": 82, "map": 99}

CC_R2_03_ACS = Candidate(
    id="CC-R2-03-ACS",
    competency="R2-03", family="acs",
    demonstrates=("The OTHER gap class, and the sharpest point of the set: the encounter DOES supply the "
                  "recent-case context the behavior asks for -- ``encounter_framing`` measures it -- and the "
                  "behavior is still NOT_ASSESSABLE, because the record carries no field for the comparison. "
                  "Declaring more does not close it; a field of the record would."),
    decision=("After a run of patients discharged with non-cardiac chest pain, decide whether this patient's own "
              "electrocardiogram and findings set the priority, against the pull of the recent run."),
    observable_component=("How the resident explains that this patient's own observations bear on the working "
                          "model (R2-03·b1), and the justification they give for the priority using "
                          "patient-specific evidence (R2-03·b3). The comparison with the recent-case context "
                          "itself (R2-03·b2) is material the encounter supplies and the record has no field for."),
    rationale=("The family's own variants include patterns the prototype does not cover, and aspirin, a consult "
               "and a reperfusion referral are modelled definitive actions, so the priority this patient needs is "
               "genuinely different from the recent run's. The curriculum's opportunity sentence for R2-03 asks "
               "the encounter to supply an explicit recent-case context, and this candidate supplies one."),
    teaching_context=("The three patients before this one presented with chest pain and went home with a "
                      "non-cardiac diagnosis."),
    turns=(
        _turn(minute=0, advance=10,
              text="Give aspirin 300 mg and refer for reperfusion now.",
              slots={"problem_representation": ("This patient's own tracing shows upsloping ST depression with "
                                                "tall symmetrical T waves, which the non-cardiac explanation "
                                                "does not cover"),
                     "management_priority": "Reperfusion now, not a period of observation",
                     "rationale": ("I am justifying the priority with this patient's own evidence: the tracing "
                                   "and the pain pattern, not the outcome of the patients before them"),
                     "reassessment_target": "Pain, tracing and pressure at ten minutes"},
              orders=(_order("acs:1", "aspirin 300 mg", "aspirin", "aspirin 300 mg"),
                      _order("acs:2", "reperfusion referral", "reperfusion_referral",
                             "refer for reperfusion now")),
              before=_ACS_1, after=_ACS_2),
    ),
)

#: The representative set. Six, and WHY six: each one is the only member that demonstrates its own piece of the
#: flow, and the five competencies left out read the same four slots of the record in the same way as one of these
#: -- adding them would raise the count without demonstrating anything new, which is the opposite of the brief.
CANDIDATES: tuple = (CC_R1_04_EDEMA, CC_R2_01_GI, CC_R1_06_HYPO, CC_R3_01_BRADY, CC_R2_04_PE, CC_R2_03_ACS)

#: Why the other five competencies are not in the set, said rather than left implicit. Not a judgment of them: each
#: is a legitimate candidate to write next, and the road to it is the same road this set already measures.
NOT_IN_THE_SET: dict = {
    "R1-03": ("Its three behaviors read ``reasoning.problem_representation`` and ``priority``, which "
              "CC-R2-01-GI-BLEED already exercises in a family whose several circulatory variables move "
              "differently. Nothing of the flow would be shown that is not shown there."),
    "R1-05": ("Same two fields again (two behaviors on the working model, one on the priority). The candidate to "
              "write next, and the first one to extend the set with, because its opportunity sentence -- a "
              "subsequent observation challenging the first explanation -- is the one most families can offer."),
    "R1-07": ("One of its three behaviors is the other authored-framing gap, which CC-R2-03-ACS already "
              "demonstrates, and CC-R2-04-PULMONARY-EMBOLISM already declares a ``no`` for it with its reason."),
    "R2-02": "Its three behaviors read the same two fields as R1-05's, in the same way.",
    "R2-05": ("Its behaviors read the working model, the priority and the reassessment -- the first two as "
              "CC-R2-01-GI-BLEED does and the third as CC-R1-06-HYPOGLYCEMIA does."),
}


def by_id(candidate_id: str) -> Candidate:
    found = next((item for item in CANDIDATES if item.id == str(candidate_id)), None)
    if found is None:
        raise CandidateError(f"{candidate_id!r} is not a candidate of this set")
    return found


# -- from a candidate to a declaration -------------------------------------------------------------------------
def program():
    """The reference programme, read and not written here."""
    import curricular_registry as cr
    return cr.emergency_medicine()


def _entry(programme: Mapping, competency: str) -> dict:
    found = next((item for item in programme.get("competencies") or () if item["code"] == str(competency)), None)
    if found is None:
        raise CandidateError(f"{competency!r} is not a competency of this programme")
    return dict(found)


def behaviors_of(candidate: Candidate, programme: Mapping | None = None) -> dict:
    """The behaviors this candidate's competency has, bound ones apart from gaps. DERIVED, never written here.

    ``offered`` are the bound behaviors: the ones a record can carry, and therefore the only ones a declared
    opportunity may name. ``outside`` are the declared gaps, each with the class and the reason
    ``curricular_behaviors.DECLARED_GAPS`` gives it -- carried BESIDE the declaration, never inside it.
    """
    import curricular_behaviors as cb
    entry = _entry(programme or program(), candidate.competency)
    bound = [item for item in entry["bindings"] if item["bound"]]
    gaps = [item for item in entry["bindings"] if not item["bound"]]
    return {
        "competency": entry["code"], "label": entry["label"], "training_year": entry.get("training_year"),
        "offered": [{"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                     "records_in": list(item["reads"]), "context": list(item["context"])} for item in bound],
        "outside": [{"behavior_id": item["behavior_id"], "behavior": item["behavior"],
                     "declared_gap": cb.declared_gap(item["behavior_id"])} for item in gaps],
        "read_from": "curricular_registry.emergency_medicine(), through curricular_behaviors.BEHAVIOR_LEXICON",
    }


def expected_evidence(candidate: Candidate, programme: Mapping | None = None) -> list:
    """Where in a Management Trace this candidate's evidence would land. DERIVED from the bindings, not authored.

    ``observation_opportunities`` asks a ``yes`` for "what in the Management Trace would show it". Writing that by
    hand would be a second copy of the lexicon; it is taken from the behaviors the declaration offers, and every
    path is checked against a REAL step of the record, so a path that is not a field fails here.
    """
    import curricular_view as cv
    found = behaviors_of(candidate, programme)
    paths = sorted({path for item in found["offered"] for path in item["records_in"]})
    unknown = [path for path in paths if path not in cv.STEP_PATHS]
    if unknown:
        raise CandidateError(f"{candidate.id}: {', '.join(unknown)} is not a field of a trace step")
    if not paths:
        raise CandidateError(f"{candidate.id}: no behavior of {candidate.competency} is bound to the record, so "
                             f"this candidate could declare no opportunity at all")
    return paths


def proposed_declaration(candidate: Candidate, programme: Mapping | None = None) -> dict:
    """The ``objectives`` block this candidate PROPOSES -- with no review signature, on purpose.

    It carries the three fields ``observation_opportunities._NEEDS['yes']`` requires and NOT the ``reviewed``
    block, because declaring an opportunity is a faculty decision and this module takes none. Verified as it
    stands, it fails with exactly one problem per competency: that a declaration says who reviewed it and when.
    """
    programme = programme or program()
    block = {
        candidate.competency: {
            "opportunity": "yes",
            "rationale": candidate.rationale,
            "observable_component": candidate.observable_component,
            "expected_evidence": tuple(expected_evidence(candidate, programme)),
            "outside_the_encounter": tuple(
                f"{item['behavior_id']}: {(item['declared_gap'] or {}).get('class') or 'NOTHING_IS_DECLARED_FOR_IT_YET'}"
                for item in behaviors_of(candidate, programme)["outside"]),
        },
    }
    for said in candidate.declares_no:
        block[str(dict(said)["competency"])] = {"opportunity": "no", "reason": str(dict(said)["reason"])}
    return block


def signed_declaration(candidate: Candidate, *, signature: Mapping, programme: Mapping | None = None) -> dict:
    """The same block with a review signature the CALLER supplies. This module never supplies a real one.

    The only signature declared here is ``FLOW_FIXTURE_SIGNATURE``, whose own words say it is not a review. It
    exists so the rest of the road can be measured past the point where a faculty decision would be; it is not one.
    """
    signature = dict(signature or {})
    if not str(signature.get("by") or "").strip() or not str(signature.get("on") or "").strip():
        raise CandidateError("a signature says who reviewed it and when; this module supplies neither")
    block = proposed_declaration(candidate, programme)
    return {code: {**said, "reviewed": dict(signature)} for code, said in block.items()}


def declaration_problems(block: Mapping, *, case_id: str = "candidate") -> list:
    """What this repository's own verifier says about a declaration. Measured through it, never restated."""
    import observation_opportunities as oo
    from objectives import OBJECTIVES
    return oo.verify_block(str(case_id), {code: dict(said) for code, said in dict(block).items()}, OBJECTIVES)


# -- from a declaration to a record ------------------------------------------------------------------------------
@contextlib.contextmanager
def _registered(case_id: str, declaration: Mapping):
    """The candidate's declaration, where a catalogue candidate's lives, for the length of one measurement.

    WHY. ``evaluation_basis.freeze`` is what copies a declaration INTO an encounter, and it reads
    ``case_assessment_bank.CANDIDATES``. Building the frozen basis by hand instead would measure a dict this module
    wrote; this measures the repository's own freeze. Nothing is committed to the bank, the key is restored
    afterwards, and a key that already exists is refused rather than shadowed.
    """
    import case_assessment_bank as bank
    if case_id in bank.CANDIDATES or case_id in bank.CASES:
        raise CandidateError(f"{case_id!r} already names a case of this repository: a candidate never shadows one")
    bank.CANDIDATES[case_id] = {"objectives": {code: dict(said) for code, said in dict(declaration).items()}}
    try:
        yield
    finally:
        bank.CANDIDATES.pop(case_id, None)


def fixture_record(candidate: Candidate, *, signature: Mapping = FLOW_FIXTURE_SIGNATURE,
                   programme: Mapping | None = None, declaration: Mapping | None = None) -> dict:
    """A finalized encounter record carrying the frozen copy ``evaluation_basis.freeze`` makes of the declaration.

    The record is a FIXTURE: no encounter was run. What is real in it is the frozen basis, which is produced by
    this repository's own freeze and is the only thing ``observation_opportunities.resolve`` reads.
    """
    import evaluation_basis as eb
    block = dict(declaration) if declaration is not None else signed_declaration(
        candidate, signature=signature, programme=programme)
    with _registered(candidate.id, block):
        basis = eb.freeze(candidate.id, frozen_at=FIXTURE_FROZEN_AT, code_version=FIXTURE_CODE_VERSION)
    spec: dict = {"clinical_case": {"id": candidate.id, "family": candidate.family},
                  "presentation": candidate.decision}
    if candidate.teaching_context:
        spec["teaching_context"] = {"prime_text": candidate.teaching_context}
    return {"id": f"fixture::{candidate.id}", "status": "completed",
            "encounter": {"evaluation_basis": basis},
            "payload": {"session": {"review_completed": True,
                                    "encounter_closed_state": {"encounter_spec": spec}}},
            "what_this_is_not": ("A fixture record, not an encounter. Its frozen basis is produced by "
                                "evaluation_basis.freeze; its turns are authored and no engine produced them.")}


def events_of(candidate: Candidate) -> list:
    """The candidate's fixture turns, as the encounter's own events. Authored, and declared as authored."""
    return [json.loads(json.dumps(turn, sort_keys=True)) for turn in candidate.turns]


def trace_of(candidate: Candidate) -> dict:
    """The deterministic record of the fixture encounter, read with NO PROFILE -- as the application reads it."""
    import clinical_trace as ct
    return ct.read(events_of(candidate), encounter={"candidate_id": candidate.id, "fixture": True},
                   arrival={"family": candidate.family})


# -- the whole flow, measured --------------------------------------------------------------------------------------
def flow(candidate: Candidate, *, signature: Mapping = FLOW_FIXTURE_SIGNATURE,
         programme: Mapping | None = None) -> dict:
    """Competency -> behaviors -> clinical decision -> DECLARED opportunity -> evidence in the Management Trace.

    Every link is measured through the module that owns it, and none of them is re-implemented here:

        behaviors        curricular_registry / curricular_behaviors   (the curriculum's own, bound or a gap)
        declaration      observation_opportunities.verify_block        (this repository's own verifier)
        freeze           evaluation_basis.freeze                      (what copies it into an encounter)
        opportunity      observation_opportunities.resolve            (the only gate, reading the frozen copy)
        record           clinical_trace.read                          (no model, no clock, no randomness)
        reading          curricular_behaviors.read                    (four states, none of them a score)

    It returns evidence. It returns no judgment, no score and no level, and an absence in it is not a failure.
    """
    import curricular_behaviors as cb
    import encounter_framing
    import observation_opportunities as oo
    programme = programme or program()
    found = behaviors_of(candidate, programme)
    proposed = proposed_declaration(candidate, programme)
    signed = signed_declaration(candidate, signature=signature, programme=programme)
    record = fixture_record(candidate, signature=signature, programme=programme, declaration=signed)
    trace = trace_of(candidate)
    framing = encounter_framing.framing_of(
        dict(record["payload"]["session"]["encounter_closed_state"]))
    reading = cb.read(trace, candidate.competency, record=record, framing=framing)
    opportunity = oo.resolve(candidate.competency, record)
    declared_no = {str(dict(said)["competency"]): oo.resolve(str(dict(said)["competency"]), record)
                   for said in candidate.declares_no}
    import clinical_trace as ct
    return {
        "schema": "competency_case_flow_v1", "candidate": candidate.id,
        "competency": candidate.competency, "training_level": found["training_year"],
        "clinical_context": candidate.family,
        "demonstrates": candidate.demonstrates,
        "clinical_decision": candidate.decision,
        "behaviors": found,
        "expected_evidence": expected_evidence(candidate, programme),
        # the declaration, before and after a signature nobody has given
        "proposed_declaration_problems": declaration_problems(proposed, case_id=candidate.id),
        "signed_declaration_problems": declaration_problems(signed, case_id=candidate.id),
        "signature_used": dict(signature),
        # the opportunity, as the repository's own gate resolves it from the frozen copy
        "opportunity": {key: opportunity.get(key) for key in
                        ("state", "eligible", "rule", "note", "declaration_source", "basis_status")},
        "opportunity_of_the_declared_no": {code: {key: said.get(key) for key in ("state", "eligible", "rule")}
                                           for code, said in declared_no.items()},
        # the record, and that it is a pure function of the events it names
        "record": {**ct.representation(trace),
                   "turns": len(trace["steps"]),
                   "reads_the_same_events": ct.reads_the_same_events(trace, events_of(candidate)),
                   "problems": ct.problems(trace),
                   "model_claims": ct.claim_problems(trace)},
        # the reading: four states, with the evidence beside each and never a score
        "reading": {"states": reading["states"],
                    "behaviors": [{"behavior_id": item["behavior_id"], "state": item["state"],
                                   "why": item.get("why"), "reads": item["reads"],
                                   "context": item.get("context") or [],
                                   "evidence": len(item.get("evidence") or []),
                                   "context_evidence": len(item.get("context_evidence") or []),
                                   "gap_class": item.get("gap_class"),
                                   "encounter_supplied_the_framing": (
                                       None if item.get("encounter_framing") is None
                                       else bool(dict(item["encounter_framing"]).get("supplied")))}
                                  for item in reading["behaviors"]],
                    "reflection_is_a_separate_source": (reading.get("reflection") or {}).get("source"),
                    "approval": reading["approval"]},
        "encounter_framing": {"supplied": list(framing.get("supplied") or ())},
        "usable_with_residents": False,
        "approval": NOT_APPROVED, "state": PROPOSED,
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }


def contrast(candidate: Candidate) -> dict:
    """The SAME competency resolved against a real case OF THE BANK, which declares nothing for it.

    This is the finding of FD-CURR-04 at the only place it bites: ``observation_opportunities.resolve``. No
    fixture declaration takes part -- the basis is frozen from the bank's own case -- and the answer is the rule
    that applied before opportunities were declared, which opens nothing. It is not a defect of that case.
    """
    import clinical_cases
    import evaluation_basis as eb
    import observation_opportunities as oo
    variants = list((clinical_cases.FAMILIES.get(candidate.family) or {}).get("variants") or ())
    case_id = str((variants[0] if variants else {}).get("id") or "")
    basis = eb.freeze(case_id, frozen_at=FIXTURE_FROZEN_AT, code_version=FIXTURE_CODE_VERSION)
    record = {"status": "completed", "encounter": {"evaluation_basis": basis},
              "payload": {"session": {"review_completed": True}}}
    said = oo.resolve(candidate.competency, record)
    declared = sorted(dict((basis.get("declaration") or {}).get("objectives") or {}))
    return {"bank_case": case_id, "codes_that_case_declares": declared,
            "competency": candidate.competency,
            "opportunity": {key: said.get(key) for key in ("state", "eligible", "rule", "note",
                                                           "declaration_source")},
            "what_it_means": ("The bank case declares its own objective codes and nothing for this competency, so "
                              "the encounter offers it by no rule. Declaring one is a faculty decision, case by "
                              "case, and neither this module nor that case's absence is a defect.")}


def historical_reading(candidate: Candidate) -> dict:
    """The same declaration read against an encounter that recorded NO reasoning at all.

    An encounter stored before the reasoning slots existed carries nothing where the evidence would be, and the
    reading must say ``INSUFFICIENT_INFORMATION`` -- about the runtime -- and never "the resident did not do it".
    The turns are the candidate's own, with the reasoning block removed: nothing else changes.
    """
    import clinical_trace as ct
    import curricular_behaviors as cb
    events = [{key: value for key, value in turn.items() if key != "reasoning"}
              for turn in events_of(candidate)]
    trace = ct.read(events, encounter={"candidate_id": candidate.id, "fixture": True,
                                       "recorded_before_the_reasoning_slots_existed": True})
    record = fixture_record(candidate)
    reading = cb.read(trace, candidate.competency, record=record)
    return {"candidate": candidate.id, "competency": candidate.competency,
            "states": reading["states"],
            "behaviors": [{"behavior_id": item["behavior_id"], "state": item["state"], "why": item.get("why")}
                          for item in reading["behaviors"]],
            "what_it_means": ("The runtime recorded nothing where this evidence would be. It is not an absence of "
                              "conduct and it is not a finding about the resident.")}


#: The candidate the two probes above are measured on, and why each one. The contrast needs a family whose bank
#: case exists (every one of the six has one); the historical reading needs a competency ALL of whose behaviors
#: read a reasoning slot, so that nothing else can supply evidence -- only R2-04's three do.
CONTRAST_CANDIDATE = CC_R2_01_GI.id
HISTORICAL_CANDIDATE = CC_R2_04_PE.id


def still_missing(candidate: Candidate | None = None) -> dict:
    """What is STILL between a candidate of this set and a resident. Measured, named, and never assumed away.

    Six different things, answered by six different people or decisions. None of them follows from another, and no
    state of any machine in this repository grants any of them.
    """
    import case_pipeline as pipe
    import case_specification as csp
    import curricular_registry as cr
    candidate = candidate or CANDIDATES[0]
    programme = program()
    found = csp.bridge(programme, candidate.competency,
                       training_level=behaviors_of(candidate, programme)["training_year"],
                       family=candidate.family)
    gap = found["executable_case_gap"]
    proposed = declaration_problems(proposed_declaration(candidate, programme), case_id=candidate.id)
    return {
        "schema": "competency_case_readiness_v1", "candidate": candidate.id,
        "missing": [
            {"what": "THE_FACULTY_SIGNATURE_OF_THE_OPPORTUNITY", "who": "a faculty member, case by case",
             "measured": proposed,
             "why": ("observation_opportunities.verify_block refuses a declaration that does not say who reviewed "
                     "it and when. This module proposes the three fields of a 'yes' and signs nothing.")},
            {"what": "THE_CLINICAL_AUTHORSHIP_OF_THE_CASE", "who": "a clinician, or the separate generation step",
             "measured": {"fields": gap["counts"][csp.NEEDS_AUTHORSHIP],
                          "arguments": [item["argument"] for item in gap["fields"]
                                        if item["class"] == csp.NEEDS_AUTHORSHIP],
                          "constructor": gap["constructor"]},
             "why": ("A candidate is a specification. The narrative, the history, the examination, the arrival "
                     "vitals, the investigations and the faculty's own fields are clinical content that nothing "
                     "deterministic produces.")},
            {"what": pipe.CURRICULAR_REVIEWED, "who": "a person, with the document in front of them",
             "measured": list(pipe.requirements_for(pipe.CURRICULAR_REVIEWED)),
             "why": pipe.STATE_MEANING[pipe.CURRICULAR_REVIEWED]},
            {"what": pipe.CLINICALLY_VALIDATED, "who": "a clinician, through the catalogue's own review",
             "measured": list(pipe.requirements_for(pipe.CLINICALLY_VALIDATED)),
             "why": pipe.STATE_MEANING[pipe.CLINICALLY_VALIDATED]},
            {"what": "THE_TWO_FRAMEWORK_APPROVALS", "who": "two separate faculty decisions",
             "measured": {"approval_today": cr.approval_of(programme),
                          "may_be_read_formatively": cr.may_be_read_formatively(programme),
                          "may_assess_competence": cr.may_assess_competence(programme)},
             "why": ("Reading a framework beside an encounter and using it to decide that a competence was "
                     "demonstrated are two different questions. Neither is granted, and the second never follows "
                     "from the first.")},
            {"what": pipe.PILOT_DECISION, "who": "a faculty decision that is postponed",
             "measured": pipe.usable_with_residents({"state": pipe.APPROVED_FOR_DEVELOPMENT}),
             "why": ("Not a state of the pipeline. Reaching its last state means development use; using a case "
                     "with a resident needs the pilot decision, and no machine here grants it.")},
        ],
        "limitations_of_this_module": [
            {"limitation": "THE_FIXTURE_ENCOUNTERS_ARE_NOT_ENCOUNTERS",
             "why": ("The turns are authored: no engine produced them and no resident typed them. They measure "
                     "the READING, not an encounter, and the record reads them as the encounter's own because "
                     "that is what makes the measurement a measurement of the reading.")},
            {"limitation": "NO_CURRICULAR_READING_REACHES_ANY_SCREEN",
             "why": ("Nothing of this module is imported by any runtime module, and no reading built here is "
                     "shown to anyone. Wiring one to a screen is a separate faculty and architectural decision.")},
            {"limitation": "NOTHING_OF_THIS_LINE_IS_PERSISTED",
             "why": ("``clinical_trace_store`` is where a representation and an interpretation are written beside "
                     "a real attempt, and it writes only for a FINALIZED attempt of the account store. A fixture "
                     "record is not an attempt: the evidence here is measured in memory and nothing is stored, so "
                     "no row of any encounter is touched.")},
            {"limitation": "THE_CANDIDATES_ARE_NOT_IN_THE_BANK",
             "why": ("A candidate is registered where a catalogue candidate lives only for the length of one "
                     "measurement, and removed afterwards. The bank is unchanged, and the measurement of "
                     "FD-CURR-04 -- 31 cases, no shared code -- still holds.")},
        ],
        "usable_with_residents": False, "approval": NOT_APPROVED, "state": PROPOSED,
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }


def set_report(*, signature: Mapping = FLOW_FIXTURE_SIGNATURE) -> dict:
    """The whole set, measured in one call. Deterministic: two runs give the same bytes."""
    import clinical_cases
    programme = program()
    flows = [flow(candidate, signature=signature, programme=programme) for candidate in CANDIDATES]
    historical = historical_reading(by_id(HISTORICAL_CANDIDATE))
    states: dict = {}
    for item in flows:
        for name, count in item["reading"]["states"].items():
            states[name] = states.get(name, 0) + count
    for name, count in historical["states"].items():
        states[name] = states.get(name, 0) + count
    return {
        "schema": "competency_case_set_v1", "program_id": programme.get("program_id"),
        "candidates": len(flows),
        "competencies_covered": sorted({item["competency"] for item in flows}),
        "competencies_of_the_programme": len(programme.get("competencies") or ()),
        "clinical_contexts_covered": sorted({item["clinical_context"] for item in flows}),
        "clinical_contexts_modelled": len(clinical_cases.FAMILIES),
        "training_levels_covered": sorted({item["training_level"] for item in flows}),
        "behavior_states_reached": dict(sorted(states.items())),
        # the two probes that make the set's claim falsifiable: what a real bank case answers for the same
        # competency, and what an encounter that recorded no reasoning answers for the same declaration
        "contrast_with_the_bank": contrast(by_id(CONTRAST_CANDIDATE)),
        "an_encounter_that_recorded_no_reasoning": historical,
        "opportunity_rules_reached": sorted({item["opportunity"]["rule"] for item in flows}
                                            | {contrast(by_id(CONTRAST_CANDIDATE))["opportunity"]["rule"]}),
        "opportunity_states_declared": sorted(
            {item["opportunity"]["state"] for item in flows}
            | {said["state"] for item in flows for said in item["opportunity_of_the_declared_no"].values()}),
        "gap_classes_reached": sorted({item["gap_class"] for found in flows
                                       for item in found["reading"]["behaviors"] if item["gap_class"]}),
        "every_candidate_proposes_without_a_signature": all(
            item["proposed_declaration_problems"] for item in flows),
        "every_record_reads_its_own_events": all(item["record"]["reads_the_same_events"] for item in flows),
        "no_record_carries_a_model_claim": not any(item["record"]["model_claims"] for item in flows),
        "not_in_the_set": dict(NOT_IN_THE_SET),
        "still_missing": still_missing(),
        "flows": flows,
        "usable_with_residents": False,
        "approval": NOT_APPROVED, "state": PROPOSED,
        "deterministic": {"model_calls": 0, "random": False, "clock": False},
        "what_this_is_not": WHAT_THIS_IS_NOT,
    }
