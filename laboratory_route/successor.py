"""Development turn coordinator, successor of the sealed GI bundle boundary.

The body preserves the predecessor's action ordering, simulated clocks,
interruption logic and transaction outside its explicit ports. Collection,
held-result release and the before-minute source check remain dependencies.
The optional specimen-wait port schedules owned waits at their decision
minute, before a prolonged reassessment. Physiological calculation remains
in the existing engines; the collector selects the independently traced
common-core sample. No runtime code cloning or monkeypatching is involved. This is not a
runtime authority grant. The predecessor equivalence is tested structurally
and with accepted encounter turns; the sealed predecessor is unchanged.
"""
from copy import deepcopy

from family_engine import (
    STUDY_NOT_PERFORMED, _case, _deferred_label, _discharge_return,
    _failure, _initialize, _minute, _order, _release_diagnostic,
    _release_due_diagnostics, _surface, _validate, not_performed_summary,
    recorded_only,
)


def execute(state, parsed, *, collector, release_due_orders, before_minute=None, specimen_waits=None, core_minute=None):
    """Execute a fully validated bundle atomically; all clocks are simulated minutes."""
    if state.get("engine_family") != "gi_bleed":
        return _failure("The development specimen route is restricted to GI hemorrhage.")
    import clinical_time
    arrested = (state.get("family_state", {}).get("vf_at") is not None
                or state.get("family_state", {}).get("arrest_at") is not None)
    recorded = None if arrested else recorded_only(parsed)
    if recorded:
        return recorded
    from laboratory_route import support
    if core_minute is not None and core_minute.assisted_delivery:
        from laboratory_route import organ
        organ.validate_orders(state, parsed.get("actions", []), core_minute.session.runner.adapter)
        support.require_unaffected_airway(state)
        support.validate_candidate_drug_bundle(state, parsed, core_minute.session.runner.adapter)
    if core_minute is not None and core_minute.assisted_delivery and support.has_invasive_adjustment(state, parsed):
        actions, error = support.validate_assisted_adjustment(state, parsed)
    else:
        actions, error = _validate(state, parsed)
    if error:
        return _failure(error)
    if arrested:
        # Arrest management is outside this build: do not run ordinary physiology as
        # though there were a circulation.
        return {"executed": False, "terminal_locked": True, "clarification": None,
                "action_summaries": [], "reassess_delay": None, "elapsed_min": 0}
    candidate = deepcopy(state)
    _initialize(candidate)
    summaries, diagnostic_orders = [], []
    collection_state = deepcopy(candidate)
    reassess = None
    started_at = int(candidate.get("sim_time", 0))
    examined_regions, study_active = [], 0
    # An order the resident said to hold until a result is back is held until
    # that result is back. The engine does not reorder it to be helpful
    # (faculty specification 2026-09-23, section 5).
    waiting_orders = [a for a in actions if a.get("after_result")]
    actions = [a for a in actions if not a.get("after_result")]
    for a in actions:
        if a["type"] == "reassessment":
            reassess = a["delay_min"]
        elif a["type"] == "diagnostic" and a.get("not_performed"):
            summaries.append(not_performed_summary(a, started_at))
        elif a["type"] == "diagnostic":
            declared = 1 if a["diagnostic"] == "ecg" else int(
                _case(candidate)["investigations"][a["diagnostic"]].get("duration_min", 0))
            declared = max(0, min(declared, 120))
            # Two different clocks (2026-09-23). The resident's own time is
            # spent performing the study or writing the request; the result
            # arrives on its own schedule, and waiting for it does not occupy
            # them. Before this, sending bloods froze the resident for ten
            # minutes and they could not treat while the patient bled.
            study_active = max(study_active,
                               clinical_time.study_active_minutes(a["diagnostic"], declared))
            wait = clinical_time.study_result_minutes(a["diagnostic"], declared)
            # A specimen records the patient at collection. Therapy during the
            # processing interval must not retrospectively change its result.
            diagnostic_orders.append((wait, collector(collection_state, a["diagnostic"], wait)))
        else:
            if a["type"] == "examination":
                examined_regions.append(a.get("region"))
            if a["type"] == "extubation" and core_minute is not None and core_minute.assisted_delivery:
                summaries.append(support.withdraw_invasive(candidate, a))
            elif a["type"] in support.AIRWAY_PHARMACOLOGY_KINDS and core_minute is not None and core_minute.assisted_delivery:
                summaries.append(support.execute_candidate_drug(candidate, a, core_minute.session.runner.adapter))
            else:
                summaries.append(_order(candidate, a))
    treatment_delay = max((s["duration_min"] for s in summaries), default=0)
    examination_delay = clinical_time.examination_minutes(examined_regions) if examined_regions else 0
    # Parallel, not summed: a nurse gives the drug while the resident examines,
    # and four studies sent together are processed together, so a turn costs the
    # longest of the things happening at once.
    #
    # A stated reassessment interval still governs the turn exactly as it did
    # before: it is when the resident chose to look again, and an infusion that
    # runs for longer keeps running into the next turn rather than holding this
    # one. Folding the administration time into the maximum delivered a
    # fifteen-minute bolus in five and broke every timed-delivery test.
    information_active = max(examination_delay, study_active)
    elapsed = (max(reassess, information_active) if reassess is not None
               else max(treatment_delay, information_active))
    due = {}
    for wait, summary in diagnostic_orders:
        due.setdefault(started_at + wait, []).append(summary)
    # Anything a previous turn left pending and that is already due.
    summaries.extend(_release_due_diagnostics(candidate, started_at))
    for summary in due.pop(started_at, []):
        summaries.append(_release_diagnostic(candidate, summary, started_at))
    # Every event of the course is recorded with where it comes from, and a critical one
    # stops the wait at its own minute: the resident is given the patient back then, not
    # at the end of the interval they asked for (Phase 0, 0F/0H).
    import event_provenance
    watch = event_provenance.Watch(candidate, source_order_ids=[
        a["_order_id"] for a in actions + waiting_orders if a.get("_order_id")])
    # Watch captures all source order ids before owned waits leave this list.
    if specimen_waits is not None:
        waiting_orders = specimen_waits.register(candidate, waiting_orders, summaries, started_at)
    if specimen_waits is not None:
        summaries.extend(specimen_waits.release(candidate))
    requested_until, interrupted = started_at + elapsed, None
    for minute in range(1, elapsed + 1):
        if before_minute is not None:
            before_minute(candidate, parsed, summaries)
        if core_minute is None:
            _minute(candidate)
        else:
            core_minute.advance(candidate, parsed, summaries, requested_until)
        candidate["sim_time"] = int(candidate.get("sim_time", 0)) + 1
        if core_minute is None:
            _surface(candidate)
        else:
            core_minute.publish_surface(candidate, parsed, summaries, requested_until)
        _discharge_return(candidate)
        for summary in due.pop(candidate["sim_time"], []):
            summaries.append(_release_diagnostic(candidate, summary, candidate["sim_time"]))
        if specimen_waits is not None:
            summaries.extend(specimen_waits.release(candidate))
        # A result that an earlier turn left pending comes back at its own
        # minute, inside whatever the resident happens to be doing then -- and
        # an order that was waiting for it runs then too.
        arrived = _release_due_diagnostics(candidate, candidate["sim_time"])
        summaries.extend(arrived)
        if arrived:
            summaries.extend(release_due_orders(candidate))
        interrupted = event_provenance.interruption(
            watch.step(candidate), requested_until=requested_until, started_at=started_at)
        if interrupted:
            elapsed = minute
            break
    # What is still not back waits for a later turn rather than holding this one.
    pending = candidate["family_state"].setdefault("pending_diagnostics", [])
    for due_at, waiting in sorted(due.items()):
        for summary in waiting:
            pending.append({"due_min": int(due_at), "summary": deepcopy(summary)})
    for order in waiting_orders:
        study = str(order.get("after_result") or "any_pending")
        held = candidate["family_state"].setdefault("deferred_orders", [])
        held.append({"after_result": study, "action": deepcopy(order),
                     "requested_at_min": started_at})
        summaries.append({
            "type": "deferred", "duration_min": 0, "after_result": study,
            "label": _deferred_label(candidate, order, study)})
    summaries.extend(release_due_orders(candidate))
    # Events the patient's course produced on its own (an endoscopy) are reported
    # at the minute they happened, not as part of the resident's order.
    summaries.extend(candidate.get("family_state", {}).pop("procedure_events", []))
    candidate.get("family_state", {}).pop("endoscopy_deferral_reported", None)
    if elapsed == 0 and summaries and any(s.get("type") not in {"consult", "reperfusion_referral", "disposition", "diagnostic", "procedure", STUDY_NOT_PERFORMED} for s in summaries):
        if core_minute is None:
            _surface(candidate)
        else:
            core_minute.publish_surface(candidate, parsed, summaries, requested_until)
    state.clear()
    state.update(candidate)
    return {"executed": True, "clarification": None, "action_summaries": summaries, "reassess_delay": reassess,
            "elapsed_min": elapsed, "interrupted": interrupted, "events": event_provenance.snapshot(watch.events)}


def advance_activity(state, minutes, *, label="", release_due_orders, before_minute=None, core_minute=None):
    """Successor of the non-order clinical clock, with the same specimen port.

    An activity contains no authored order. Its label is a description, never
    parsed as an instruction. With the original release port and no checkpoint,
    this preserves the predecessor's ordinary interval semantics for GI.
    A result already due at the start of the interval is released immediately
    rather than leaving an associated held order waiting for another result.
    """
    if state.get("engine_family") != "gi_bleed":
        raise ValueError("GI_DEVELOPMENT_ACTIVITY_REQUIRES_GI")
    minutes = max(0, int(minutes or 0))
    candidate = deepcopy(state)
    _initialize(candidate)
    if candidate["family_state"].get("vf_at") is not None or candidate["family_state"].get("arrest_at") is not None:
        return {"elapsed_min": 0, "action_summaries": []}
    summaries = _release_due_diagnostics(candidate, int(candidate.get("sim_time", 0)))
    if summaries:
        summaries.extend(release_due_orders(candidate))
    requested_until = int(candidate.get("sim_time", 0)) + minutes
    for _ in range(minutes):
        if before_minute is not None:
            before_minute(candidate, None, summaries)
        if core_minute is None:
            _minute(candidate)
        else:
            core_minute.advance(candidate, None, summaries, requested_until)
        candidate["sim_time"] = int(candidate.get("sim_time", 0)) + 1
        if core_minute is None:
            _surface(candidate)
        else:
            core_minute.publish_surface(candidate, None, summaries, requested_until)
        _discharge_return(candidate)
        arrived = _release_due_diagnostics(candidate, candidate["sim_time"])
        summaries.extend(arrived)
        if arrived:
            summaries.extend(release_due_orders(candidate))
    summaries.extend(candidate.get("family_state", {}).pop("procedure_events", []))
    state.clear()
    state.update(candidate)
    return {"elapsed_min": minutes, "action_summaries": summaries, "label": str(label)}
