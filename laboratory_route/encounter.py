"""Explicit headless development encounter using the real order pipeline.

This is an explicitly scoped development route, not an application runtime
grant or another physiology engine. The versioned turn coordinator exposes
specimen collection and held-order release as dependencies; the sealed
physiological primitives and all other encounters remain unchanged.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from functools import partial
from uuid import uuid4

import family_engine
import pilot_acceptance

from laboratory_route import collection, successor, source_control, minute_port
from laboratory_route import AVAILABILITY, SPECIMEN

SEALED_SOURCE = "60b24ec7191845daa26b20c4a163af0bec39a42f9d6ce98eacb57f2170404ed1"
STATUS = "DEVELOPMENT_SPECIMEN_NOT_A_RUNTIME_GRANT"


def _bind_collection(collector, release_due_orders=None, before_minute=None, specimen_waits=None, core_minute=None):
    """Bind the explicitly scoped specimen ports; fail closed on source drift."""
    source = Path(family_engine.__file__).read_bytes()
    original = family_engine.execute_family_bundle
    if (sha256(source).hexdigest() != SEALED_SOURCE
            or original.__globals__ is not vars(family_engine)
            or original.__code__.co_name != "execute_family_bundle"
            or "_diagnostic" not in original.__code__.co_names):
        raise collection.CollectionRefused("SEALED_COLLECTION_BOUNDARY_CHANGED")
    return partial(successor.execute, collector=collector,
                   release_due_orders=(release_due_orders
                                       if release_due_orders is not None
                                       else family_engine._release_due_orders),
                   before_minute=before_minute, specimen_waits=specimen_waits, core_minute=core_minute)


def _identifier(summary):
    facts = summary.get("common_core_collection") or {}
    return facts.get("specimen_id")


def _require(condition, reason):
    if not condition:
        raise collection.CollectionRefused(reason)


def _release_for_exact_specimen(state, journal, created, owned_studies=collection.OWNED):
    """Filter the existing logistical release, leaving treatment execution to it.

    A result in the study slot by name is not evidence that the requested new
    specimen is back. Do not remove the old reading from the patient's record.
    The held item retains the identity of the specific ordered/pending sample.
    """
    family = state["family_state"]
    held = family.get("deferred_orders") or []
    if not held:
        return []
    if not any(item.get("after_result") in owned_studies for item in held):
        return family_engine._release_due_orders(state)
    eligible, blocked, proof = [], [], {}
    now = state["sim_time"]
    for item in held:
        study = item.get("after_result")
        if study not in owned_studies:
            eligible.append(item)
            continue
        placed = item["requested_at_min"]
        identity = item.get("development_specimen_id")
        if identity is None:
            candidates = [
                key for key, record in journal.items()
                if record["diagnostic_type"] == study
                and record["collection"]["reading"][SPECIMEN]["minute"] <= placed
                and record["collection"]["reading"][AVAILABILITY]["minute"] >= placed
            ]
            current = [key for key in candidates if key in created
                       and journal[key]["collection"]["reading"][SPECIMEN]["minute"] == placed]
            if current:
                candidates = current
            if candidates:
                latest = max(journal[key]["collection"]["reading"][SPECIMEN]["minute"]
                             for key in candidates)
                candidates = [key for key in candidates
                              if journal[key]["collection"]["reading"][SPECIMEN]["minute"] == latest]
            _require(len(candidates) == 1, "NO_UNAMBIGUOUS_SPECIMEN_FOR_HELD_ORDER")
            identity = candidates[0]
            item["development_specimen_id"] = identity
        _require(identity in journal, "HELD_ORDER_SPECIMEN_MISSING")
        record = journal[identity]
        reading = record["collection"]["reading"]
        _require(record["diagnostic_type"] == study, "HELD_ORDER_SPECIMEN_STUDY_CHANGED")
        due = reading[AVAILABILITY]["minute"]
        result = {**record["sample_result"], "time_min": due}
        expected = {"diagnostic_type": study, "result": result}
        if due > now or expected not in state.get("diagnostic_history", []):
            blocked.append(item)
            continue
        eligible.append(item)
        proof[id(item)] = {
            "specimen_id": identity, "diagnostic_type": study,
            "sample_result": result, "available_at_min": due,
            "executed_at_min": now,
        }
    # Keep the original logistics for every unrelated wait and the original
    # order executor for EVERY treatment. The full diagnostic history and
    # current readings remain visible to it. Preserve the original queue order.
    family["deferred_orders"] = eligible
    summaries = family_engine._release_due_orders(state)
    remaining = {id(item) for item in family.get("deferred_orders") or []}
    released = [item for item in eligible if id(item) not in remaining]
    _require(len(released) == len(summaries), "HELD_ORDER_RECEIPT_MISMATCH")
    for item, summary in zip(released, summaries):
        if id(item) in proof:
            _require(summary.get("released_after") == item["after_result"]
                     and summary.get("held_from_min") == item["requested_at_min"],
                     "HELD_ORDER_RECEIPT_MISMATCH")
            summary["specimen_release"] = proof[id(item)]
    remaining.update(id(item) for item in blocked)
    family["deferred_orders"] = [item for item in held if id(item) in remaining]
    return summaries


class _SpecimenWaitPort:
    """Respect the minute of an explicit wait even inside a long turn.

    Non-owned waits keep the sealed scheduling behavior. This adapter neither
    executes treatment nor predicts its result; the existing scheduler does
    that once the matching specimen is available.
    """
    def __init__(self, journal, created, owned_studies=collection.OWNED):
        self.journal, self.created = journal, created
        self.owned_studies = owned_studies

    def register(self, state, waiting, summaries, now):
        late = []
        for action in waiting:
            study = action.get("after_result")
            if study not in self.owned_studies:
                late.append(action)
                continue
            state["family_state"].setdefault("deferred_orders", []).append({
                "after_result": study, "action": deepcopy(action), "requested_at_min": now,
            })
            summaries.append({"type": "deferred", "duration_min": 0, "after_result": study,
                              "label": family_engine._deferred_label(state, action, study)})
        return late

    def release(self, state):
        family = state["family_state"]
        held = family.get("deferred_orders") or []
        owned = [item for item in held if item.get("after_result") in self.owned_studies]
        if not owned:
            return []
        family["deferred_orders"] = owned
        receipts = _release_for_exact_specimen(state, self.journal, self.created, self.owned_studies)
        remaining = {id(item) for item in family.get("deferred_orders") or []}
        remaining.update(id(item) for item in held if item.get("after_result") not in self.owned_studies)
        family["deferred_orders"] = [item for item in held if id(item) in remaining]
        return receipts


class DevelopmentEncounter:
    """An opt-in test-room encounter, with transactional specimen provenance.

    An unsuccessful collection or publication discards the entire working
    encounter (including ledger, shadow, time, and pending results). It does
    not retry using legacy measurements. A failure stops this attempt.
    """
    def __init__(self, variant, *, generation=None, bound_tone=False, core_source_control=False,
                 require_certified=False, core_hb_minute=False, core_gas_panel=False, application_state=None, congestion_witness=None, venous_witness=None, assisted_delivery=None):
        _require(pilot_acceptance.family_of(variant) == "gi_bleed", "NOT_A_GI_ENCOUNTER")
        self.generation = generation if generation is not None else uuid4().hex
        _require(not core_gas_panel or (bound_tone and core_hb_minute and require_certified and core_source_control),
                 "GI_GAS_PANEL_REQUIRES_STRICT_BOUND_ROUTE")
        _require(assisted_delivery is None or core_gas_panel, "GI_ASSISTED_DELIVERY_REQUIRES_STRICT_GAS_ROUTE")
        self._encounter = pilot_acceptance.Encounter(variant, application_state=application_state)
        self._certified = require_certified
        self._lineage = None
        if require_certified:
            self._lineage = self._check_lineage()
        self._encounter.shadow = pilot_acceptance.gi_development_shadow(
            self._encounter.state,
            generation=self.generation,
            bound_tone=bound_tone,
            compare_legacy=not require_certified, acid_base=core_gas_panel,
            congestion_witness=congestion_witness, assisted_delivery=assisted_delivery,
        )
        session = self._encounter.shadow
        _require(session is not None and not session.failures and not session.gaps,
                 f"NO_VALID_GI_CORE_SESSION: {getattr(session, 'failures', None)!r}")
        _require(not core_hb_minute or (require_certified and core_source_control),
                 "GI_HB_MINUTE_REQUIRES_CERTIFIED_SOURCE_ROUTE")
        _require(venous_witness is None or (core_gas_panel and venous_witness == "AUTHORED_PAIR_LINEAR"),
                 "GI_VENOUS_WITNESS_REQUIRES_STRICT_ARTERIAL_PROFILE")
        session._gi_venous_witness = venous_witness
        self.core_hb_minute = core_hb_minute
        self.core_gas_panel = core_gas_panel
        self.congestion_witness = congestion_witness
        self.arrival_model = None
        if core_gas_panel:
            _, _, derived, digest = collection._exact_minute(
                self._encounter.state, session, self.generation)
            self.arrival_model = {"state_digest": digest,
                                  "authored_respiratory_rate": self._encounter.state["observable"]["respiratory_rate"],
                                  "model_respiratory_rate": derived["respiratory_rate"],
                                  "adapter": session.runner.adapter.version,
                                  "arrival_is_authored": True}
            if venous_witness is not None:
                self.arrival_model["venous_witness"] = {"name": venous_witness, "clinical_validation": False}
            if congestion_witness is not None:
                self.arrival_model["congestion_witness"] = {
                    "name": congestion_witness, "pump_reserve": session.runner.anchors.pump_reserve,
                    "preload_knee": session.runner.profile.congestion_preload_knee,
                    "gas_exchange": {name: getattr(session.runner.profile, name) for name in (
                        "lung_water_to_gas_exchange_gain", "spo2_per_gas_exchange_unit",
                        "oxygen_response_loss_per_gas_exchange_unit")},
                    "source": "GI_REFERENCE_RESERVE_BAND_AND_SYNTHETIC_COMMON_GAS_REFERENCE",
                    "clinical_validation": False}
        self.core_source_control = core_source_control
        self.specimens = {}
        self.activities = []
        self.halted = None
        self.halted_evidence = None

    def _check_lineage(self):
        result = pilot_acceptance.gi_development_lineage()
        _require(result.get("ok") is True, "GI_DEVELOPMENT_REQUIRES_REAL_CERTIFIED_CORE")
        identity = (result.get("active_core"), result.get("live_digest"))
        _require(all(identity), "GI_DEVELOPMENT_LINEAGE_IDENTITY_MISSING")
        _require(self._lineage is None or self._lineage == identity,
                 "GI_DEVELOPMENT_LINEAGE_CHANGED")
        return identity

    @property
    def encounter(self):
        return self._encounter

    @property
    def shadow(self):
        return self._encounter.shadow

    @property
    def entries(self):
        return self._encounter.entries

    @property
    def state(self):
        return self._encounter.state

    def order(self, text):
        return self._advance(text=text)

    def activity(self, label, minutes):
        """Clinical time without a decision or order; preserve the same transaction."""
        _require(isinstance(label, str) and bool(label.strip()), "MISSING_ACTIVITY_LABEL")
        _require(type(minutes) is int and minutes > 0, "INVALID_ACTIVITY_DURATION")
        return self._advance(activity=(label, minutes))

    def execute_parsed(self, parsed, tagged_actions):
        """The ordinary page has already parsed, gated and split this bundle.

        Reuse the transactional port without parsing, judging or opening a
        second management trace. The caller still owns its order ledger.
        """
        return self._advance(bundle=(parsed, tagged_actions))

    def _advance(self, *, text=None, activity=None, bundle=None):
        _require(self.halted is None, "DEVELOPMENT_ENCOUNTER_HALTED")
        if self._certified:
            try:
                self._check_lineage()
            except Exception as exc:
                self.halted = str(exc)
                raise
        working = deepcopy(self._encounter)
        journal = deepcopy(self.specimens)
        start = working.minute
        before_ids = tuple(key for key, item in journal.items()
                           if item["released_at_min"] is not None)
        # A historical result may remain in history after a newer result has
        # replaced it in the current study slot. Neither implies the resident
        # actually looked at it.
        latest_before = {
            journal[key]["diagnostic_type"]: key for key in before_ids
            if working.state.get("diagnostics", {}).get(journal[key]["diagnostic_type"])
            == journal[key]["released_result"]
        }
        first_history = len(working.state.get("diagnostic_history") or [])
        created = []
        session = working.shadow
        source_checks = []
        source_before = session.capture(working.state)
        core_minute = (minute_port.CoreHbMinutePort(session, source_before, self.generation,
                                                  f"t{working._turns}")
                       if self.core_hb_minute else None)

        def collect(state, diagnostic, duration):
            summary = collection.collect(state, diagnostic, duration,
                                         session=session, generation=self.generation,
                                         original=family_engine._diagnostic)
            audit = summary.get("common_core_collection") or {}
            if audit.get("status") == STATUS:
                identity = f"{session.generation}:{working._turns}:{len(created)}"
                _require(identity not in journal, "DUPLICATE_SPECIMEN_IDENTITY")
                audit["specimen_id"] = identity
                created.append(identity)
                journal[identity] = {
                    "specimen_id": identity,
                    "diagnostic_type": diagnostic,
                    "collection": deepcopy(audit),
                    "sample_result": deepcopy(summary["result"]),
                    "released_at_min": None,
                    "released_result": None,
                }
            return summary

        def release_due_orders(state):
            return _release_for_exact_specimen(state, journal, created, collection.owned_studies(session))

        def before_minute(candidate, parsed, summaries):
            if not source_control.due(candidate):
                return
            # The scheduled check sees only receipts already generated in the
            # actual validated turn, not hypothetical future orders. The real
            # session still observes the entire settled turn once, below.
            preview = deepcopy(session)
            if parsed is None:
                preview.observe_time(source_before, candidate, {"action_summaries": summaries})
            else:
                preview.observe(source_before, candidate, parsed,
                                {"executed": True, "action_summaries": summaries},
                                parsed["actions"], f"t{working._turns - 1}")
            check = source_control.decide(candidate, preview, self.generation, allow_unsettled=True)
            if self.core_hb_minute:
                check["prior_state_hb"] = check.pop("legacy_hb")
                check["prior_state_hb_source"] = "COMMON_CORE_DEVELOPMENT"
                if candidate["sim_time"] > 0:
                    check["prior_state_sbp"] = check.pop("legacy_sbp")
                    check["prior_state_sbp_source"] = "COMMON_CORE_DEVELOPMENT"
            source_checks.append(check)

        try:
            executor = _bind_collection(
                collect, release_due_orders,
                before_minute if self.core_source_control else None,
                _SpecimenWaitPort(journal, created, collection.owned_studies(session)), core_minute)
            if bundle is not None:
                parsed, tagged = deepcopy(bundle)
                submission = f"t{working._turns}"
                working._turns += 1
                if core_minute is not None and core_minute.assisted_delivery:
                    import order_ledger
                    _require([order_ledger.strip_tags(a) for a in tagged] == parsed["actions"],
                             "GI_ASSISTED_TAGGED_ACTIONS_DO_NOT_MATCH")
                    parsed = {**parsed, "actions": deepcopy(tagged)}
                    from laboratory_route import support
                    if support.has_invasive_adjustment(working.state, parsed):
                        normalized, error = support.validate_assisted_adjustment(working.state, parsed)
                        _require(not error, error)
                        tagged = normalized
                        parsed = {**parsed, "actions": normalized}
                result = executor(working.state, parsed)
                session.observe(source_before, working.state, parsed, result, tagged, submission)
                entry = {"entry_type": "application_bundle", "decision_time_min": start,
                         "response_time_min": working.minute,
                         "action_summaries": deepcopy(result.get("action_summaries") or []),
                         "application_result": result}
                working.entries.append(entry)
            elif activity is None:
                working._development_bundle_executor = executor
                if core_minute is not None and core_minute.assisted_delivery:
                    from laboratory_route import support
                    working._development_normalize_bundle = support.normalize_assisted_bundle
                    working._development_bundle_splitter = partial(support.split_assisted_bundle, enabled=True)
                entry = working.order(text)
                del working._development_bundle_executor
                if core_minute is not None and core_minute.assisted_delivery:
                    del working._development_normalize_bundle
                    del working._development_bundle_splitter
            else:
                label, duration = activity
                result = successor.advance_activity(
                    working.state, duration, label=label,
                    release_due_orders=release_due_orders,
                    before_minute=before_minute if self.core_source_control else None,
                    core_minute=core_minute)
                session.observe_time(source_before, working.state, result)
                _require(not created, "ACTIVITY_CANNOT_CREATE_SPECIMENS")
                entry = {
                    "entry_type": "information_activity", "label": label,
                    "started_at_min": start, "ended_at_min": working.minute,
                    "elapsed_min": result["elapsed_min"],
                    "action_summaries": deepcopy(result["action_summaries"]),
                    "not_a_resident_order": True,
                }
            acknowledged, unresolved = collection.classify_gaps(session)
            _require(not session.failures and not session.runner.failures and not unresolved,
                     f"CORE_SESSION_HAS_UNRESOLVED_GAPS: {session.failures!r} {unresolved!r}")
            pending = {}
            for item in working.state["family_state"].get("pending_diagnostics") or []:
                identity = _identifier(item["summary"])
                if identity is not None:
                    _require(identity not in pending, "DUPLICATE_PENDING_SPECIMEN")
                    pending[identity] = item
            history = list((working.state.get("diagnostic_history") or [])[first_history:])
            for summary in entry["action_summaries"]:
                identity = _identifier(summary)
                if identity is None:
                    continue
                _require(identity in journal, "UNRECOGNIZED_RELEASED_SPECIMEN")
                record = journal[identity]
                _require(record["released_at_min"] is None, "SPECIMEN_RELEASED_TWICE")
                _require(summary["common_core_collection"] == record["collection"],
                         "SPECIMEN_PROVENANCE_CHANGED")
                reading = record["collection"]["reading"]
                due = reading[AVAILABILITY]["minute"]
                result = summary["result"]
                expected = {**record["sample_result"], "time_min": due}
                _require(result == expected and due <= working.minute,
                         "SPECIMEN_RESULT_OR_RELEASE_CLOCK_CHANGED")
                history_entry = {"diagnostic_type": record["diagnostic_type"], "result": result}
                _require(history_entry in history, "SPECIMEN_NOT_WRITTEN_TO_HISTORY")
                history.remove(history_entry)
                record["released_at_min"] = due
                record["released_result"] = deepcopy(result)
            for identity, record in journal.items():
                if record["released_at_min"] is not None:
                    _require(identity not in pending, "RELEASED_SPECIMEN_STILL_PENDING")
                    continue
                _require(identity in pending, "UNRELEASED_SPECIMEN_LOST")
                item = pending.pop(identity)
                reading = record["collection"]["reading"]
                _require(item["due_min"] == reading[AVAILABILITY]["minute"]
                         and item["summary"]["result"] == record["sample_result"]
                         and item["summary"]["common_core_collection"] == record["collection"],
                         "PENDING_SPECIMEN_CHANGED")
            _require(not pending, "UNRECOGNIZED_PENDING_SPECIMEN")
            for summary in entry["action_summaries"]:
                proof = summary.get("specimen_release")
                if proof is None:
                    continue
                record = journal.get(proof["specimen_id"])
                _require(record is not None
                         and record["diagnostic_type"] == proof["diagnostic_type"]
                         and record["released_at_min"] == proof["available_at_min"]
                         and record["released_result"] == proof["sample_result"]
                         and record["released_at_min"] <= proof["executed_at_min"] <= working.minute,
                         "HELD_RELEASE_NOT_RECONCILED_WITH_SPECIMEN_JOURNAL")
            if source_checks or (core_minute is not None and (core_minute.readings or core_minute.surface_readings)):
                # A provisional in-turn replay may NEVER get a different
                # physiological state from the final receipt-driven replay.
                # If the partial action history was insufficient, roll back
                # the whole encounter rather than publish the decision.
                final_input = session.runner.replay_input().to_dict()["scenario"]
                final_course, _, _ = session.replay_primitive()(final_input)
                for check in source_checks:
                    _require(final_course.states[check["decision_minute"]].digest()
                             == check["core_state_digest"],
                             "SOURCE_CONTROL_PREVIEW_DISAGREES_WITH_SETTLED_REPLAY")
                if source_checks:
                    entry["development_source_control"] = source_checks
                if core_minute is not None:
                    core_minute.reconcile(final_course, working.minute, working.state)
                    entry["development_hb_minutes"] = deepcopy(core_minute.readings)
                    entry["development_core_surface"] = deepcopy(core_minute.surface_readings)
            # Availability is not proof of cognition: do not write a known-at
            # minute. Record only what could actually be read at this decision.
            entry["development_laboratory"] = {
                ("decision_minute" if activity is None else "activity_started_at_min"): start,
                ("released_history_before_decision" if activity is None else "released_history_before_activity"): list(before_ids),
                ("current_results_before_decision" if activity is None else "current_results_before_activity"): latest_before,
                "collected": list(created),
                "available_after_response": [
                    key for key, item in journal.items() if item["released_at_min"] is not None],
                "knowledge_not_inferred": True,
            }
        except Exception as exc:
            self.halted = str(exc)
            self.halted_evidence = deepcopy(getattr(exc, "evidence", None))
            raise
        self._encounter = working
        self.specimens = journal
        if activity is not None:
            self.activities.append(entry)
        return entry
