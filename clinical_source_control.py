"""D6: definitive control of the bleeding source, as five DECLARED outcomes over the bleeding rate.

WHAT THIS ANSWERS. The management trace stops at a frontier: the resident can ask for definitive control and the
encounter ends there, because nothing downstream of the request is modelled. This module models what happens after
the attempt -- successful haemostasis, partial haemostasis, failure, rebleeding and the recovery that follows a
bleeding that has actually stopped -- WITHOUT inventing a hazard and without touching the common core.

THE TWO THINGS IT KEEPS APART, which is what the faculty asked for:

  * the LOGISTIC PROCESS: a request is made at one minute and the attempt happens at another. The delay between
    them is availability, not physiology: an endoscopy suite, a team, a transfer. It is declared per scenario and
    is never a consequence of how sick the patient is;
  * the PATHOPHYSIOLOGICAL MECHANISM: what the bleeding rate does from the attempt onwards. That is the only thing
    the patient's physiology sees, and it is expressed as a MULTIPLIER of the rate the encounter already had, never
    as a new absolute rate. The scale of the absolute rate is a separate, open question (FD-RATE) and this module
    does not touch it.

WHY THE OUTCOMES ARE SCENARIOS AND NOT A DICE ROLL. The published rebleeding figures are DAY-scale: about 12 % at
three days after endoscopic haemostasis, under 10 % with a proton-pump inhibitor, 8.94 % pooled, and by Forrest
class 23 % for Ia, 5 % for Ib, 11 % for IIa and 18 % for IIb. A two-hour encounter sees a small fraction of that,
and a simulator that must be reproducible byte for byte cannot sample a hazard: the same encounter would stop being
the same encounter. So each outcome is a scenario a case DECLARES, with the published figure beside it as the
reason it is worth representing at all -- not as a probability this module applies.

WHAT IT IS NOT. Not wired: no adapter, no engine and no authority reads this module, and the twenty review
trajectories do not change. Not a calibration: every magnitude is a candidate. Not approved: D6 is authorized for
EXPERIMENTAL DEVELOPMENT and the clinical approval of these numbers is a later decision.
"""
from __future__ import annotations

from types import MappingProxyType
from typing import Any, Mapping, Sequence

MODULE_VERSION = "D6-SOURCE-CONTROL-CANDIDATE-1"
STATUS = "EXPERIMENTAL_DEVELOPMENT_CANDIDATE"
CLINICALLY_APPROVED = False
WIRED_INTO_ANY_ENGINE = False
DECISION_REFERENCE = "docs/COLA_DECISIONES_AI_ADVISOR.md FD-E4-29 (D6)"

#: The published figures, with what each one IS: evidence, never a parameter this module applies.
LITERATURE = MappingProxyType({
    "rebleeding_after_endoscopic_haemostasis_3_days": MappingProxyType({
        "value": "about 12 %", "class": "PUBLISHED", "scale": "three days, not two hours"}),
    "rebleeding_with_a_proton_pump_inhibitor": MappingProxyType({
        "value": "under 10 %", "class": "PUBLISHED", "scale": "three days, not two hours"}),
    "rebleeding_pooled": MappingProxyType({"value": "8.94 %", "class": "PUBLISHED", "scale": "days"}),
    "rebleeding_by_forrest_class": MappingProxyType({
        "value": "Ia 23 %, Ib 5 %, IIa 11 %, IIb 18 %", "class": "PUBLISHED", "scale": "days"}),
    "why_not_sampled": MappingProxyType({
        "value": "a reproducible simulator cannot sample a hazard: the same encounter would stop being the same "
                 "encounter, and the trace would stop being re-derivable", "class": "MODELLED"}),
})

#: The five outcomes. ``after`` is the multiplier of the rate the encounter already had, from the attempt onwards.
#: ``rebleed_at`` is minutes AFTER the attempt, and ``rebleed_to`` the multiplier from then on. None means never.
OUTCOMES: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "SUCCESSFUL_HAEMOSTASIS": MappingProxyType({
        "after": 0.0, "rebleed_at": None, "rebleed_to": None,
        "means": "the bleeding stops at the attempt and does not come back within the encounter",
        "literature": "the common outcome of endoscopic haemostasis"}),
    "PARTIAL_HAEMOSTASIS": MappingProxyType({
        "after": 0.4, "rebleed_at": None, "rebleed_to": None,
        "means": "the bleeding slows but does not stop: the patient keeps losing blood, more slowly",
        "literature": "MODELLED: the fraction is a candidate, not a published number"}),
    "FAILED_HAEMOSTASIS": MappingProxyType({
        "after": 1.0, "rebleed_at": None, "rebleed_to": None,
        "means": "the attempt changes nothing: the bleeding continues exactly as it was",
        "literature": "MODELLED: that failure leaves the rate unchanged is the simplest representation, not a "
                      "measured one"}),
    "REBLEEDING_AFTER_HAEMOSTASIS": MappingProxyType({
        "after": 0.0, "rebleed_at": 45, "rebleed_to": 1.0,
        "means": "the bleeding stops, and then starts again at the same rate",
        "literature": "about 12 % at three days; the minute within a two-hour encounter is MODELLED"}),
    "REBLEEDING_SLOWER_AFTER_HAEMOSTASIS": MappingProxyType({
        "after": 0.0, "rebleed_at": 45, "rebleed_to": 0.5,
        "means": "the bleeding stops and comes back more slowly than before",
        "literature": "MODELLED: a second bleeding need not match the first"}),
})

#: The logistic delay of each declared process, in minutes between the request and the attempt. NOT physiology.
PROCESSES: Mapping[str, Mapping[str, Any]] = MappingProxyType({
    "SUITE_READY": MappingProxyType({"delay_min": 15, "means": "the endoscopy suite and team are available now"}),
    "ROUTINE_AVAILABILITY": MappingProxyType({"delay_min": 45, "means": "the usual wait for a daytime list"}),
    "OUT_OF_HOURS": MappingProxyType({"delay_min": 90, "means": "the team has to be called in"}),
    "NOT_AVAILABLE": MappingProxyType({"delay_min": None, "means": "no attempt happens within this encounter"}),
})


class SourceControlError(ValueError):
    """A scenario this module refuses to build. It fails closed; it never substitutes an outcome."""


def attempt_minute(process: str, *, requested_at: int) -> int | None:
    """When the attempt happens, from the request and the declared availability. None: it does not happen."""
    if process not in PROCESSES:
        raise SourceControlError(f"{process!r} is not a declared process")
    if not isinstance(requested_at, int) or isinstance(requested_at, bool) or requested_at < 0:
        raise SourceControlError("the request minute is a whole number of minutes from arrival")
    delay = PROCESSES[process]["delay_min"]
    return None if delay is None else requested_at + int(delay)


def multiplier_series(outcome: str, process: str, *, requested_at: int, horizon: int) -> list:
    """The bleeding-rate multiplier, minute by minute, from arrival to the horizon.

    1.0 while nothing has been done, then the outcome's own multiplier from the attempt, and the rebleeding
    multiplier from its own minute. Expressed as a multiplier on purpose: the absolute scale of the rate is a
    separate open question and this module does not touch it.
    """
    if outcome not in OUTCOMES:
        raise SourceControlError(f"{outcome!r} is not a declared outcome")
    if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 1:
        raise SourceControlError("the horizon is a whole number of minutes")
    attempt = attempt_minute(process, requested_at=requested_at)
    row = OUTCOMES[outcome]
    rebleed_at = None
    if attempt is not None and row["rebleed_at"] is not None:
        rebleed_at = attempt + int(row["rebleed_at"])
    out = []
    for minute in range(0, horizon + 1):
        if attempt is None or minute < attempt:
            out.append(1.0)
        elif rebleed_at is not None and minute >= rebleed_at:
            out.append(float(row["rebleed_to"]))
        else:
            out.append(float(row["after"]))
    return out


def scenario(outcome: str, process: str, *, requested_at: int, horizon: int = 120) -> dict:
    """One declared source-control scenario: its process, its mechanism and the series the physiology would see."""
    series = multiplier_series(outcome, process, requested_at=requested_at, horizon=horizon)
    attempt = attempt_minute(process, requested_at=requested_at)
    stopped = [minute for minute, value in enumerate(series) if value == 0.0]
    return {
        "module_version": MODULE_VERSION, "outcome": outcome, "process": process,
        "logistics": {"requested_at": requested_at, "attempt_at": attempt,
                      "delay_min": PROCESSES[process]["delay_min"],
                      "is_physiology": False,
                      "means": PROCESSES[process]["means"]},
        "mechanism": {"multiplier_after_the_attempt": OUTCOMES[outcome]["after"],
                      "rebleeds_at_minute": (None if attempt is None or OUTCOMES[outcome]["rebleed_at"] is None
                                             else attempt + int(OUTCOMES[outcome]["rebleed_at"])),
                      "multiplier_after_the_rebleeding": OUTCOMES[outcome]["rebleed_to"],
                      "means": OUTCOMES[outcome]["means"], "literature": OUTCOMES[outcome]["literature"]},
        "series": series, "horizon": horizon,
        "minutes_without_bleeding": len(stopped),
        "bleeding_has_stopped_by_the_horizon": bool(series and series[-1] == 0.0),
        "recovery_is_possible_from": (stopped[0] if stopped else None),
        "what_this_is_not": ("a calibration, a probability this module applies, or anything any engine reads: the "
                            "outcome is declared by the case, not drawn"),
    }


def scenarios(*, requested_at: int = 20, horizon: int = 120) -> dict:
    """Every declared outcome under every declared process, for a reviewer to see the whole set at once."""
    return {f"{outcome}@{process}": scenario(outcome, process, requested_at=requested_at, horizon=horizon)
            for outcome in OUTCOMES for process in PROCESSES}


def statement() -> dict:
    return {"module_version": MODULE_VERSION, "status": STATUS, "clinically_approved": CLINICALLY_APPROVED,
            "wired_into_any_engine": WIRED_INTO_ANY_ENGINE, "decision_reference": DECISION_REFERENCE,
            "outcomes": {name: dict(row) for name, row in OUTCOMES.items()},
            "processes": {name: dict(row) for name, row in PROCESSES.items()},
            "literature": {name: dict(row) for name, row in LITERATURE.items()},
            "what_it_keeps_apart": ("the logistic process -- when the attempt happens -- from the "
                                    "pathophysiological mechanism -- what the bleeding rate does afterwards")}
