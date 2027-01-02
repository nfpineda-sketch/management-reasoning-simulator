"""Explicit headless development encounter using the real order pipeline.

This is a *temporary experimental seam*, not a successor of the sealed engine,
an application runtime grant, or another physiology engine. For the specific
sealed source revision below, bind the existing bundle code to a private
namespace with its specimen collection and release gate replaced. Neither the module's
globals nor any other encounter change. The public application has no import
or switch for this seam. A durable live route requires declared succession of
the collection boundary and the existing authority gates.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from types import FunctionType
from uuid import uuid4

import family_engine
import pilot_acceptance
import runtime_shadow

from laboratory_route import collection
from laboratory_route import AVAILABILITY, SPECIMEN

SEALED_SOURCE = "60b24ec7191845daa26b20c4a163af0bec39a42f9d6ce98eacb57f2170404ed1"
STATUS = "DEVELOPMENT_SPECIMEN_NOT_A_RUNTIME_GRANT"


def _bind_collection(collector, release_due_orders=None):
    """Bind the explicitly scoped specimen ports; fail closed on source drift."""
    source = Path(family_engine.__file__).read_bytes()
    original = family_engine.execute_family_bundle
    if (sha256(source).hexdigest() != SEALED_SOURCE
            or original.__globals__ is not vars(family_engine)
            or original.__code__.co_name != "execute_family_bundle"
            or "_diagnostic" not in original.__code__.co_names):
        raise collection.CollectionRefused("SEALED_COLLECTION_BOUNDARY_CHANGED")
    namespace = {**original.__globals__, "_diagnostic": collector}
    if release_due_orders is not None:
        namespace["_release_due_orders"] = release_due_orders
    executor = FunctionType(original.__code__, namespace, original.__name__,
                            original.__defaults__, original.__closure__)
    executor.__kwdefaults__ = original.__kwdefaults__
    return executor


def _identifier(summary):
    facts = summary.get("common_core_collection") or {}
    return facts.get("specimen_id")


def _require(condition, reason):
    if not condition:
        raise collection.CollectionRefused(reason)


def _release_for_exact_specimen(state, journal, created):
    """Filter the existing logistical release, leaving treatment execution to it.

    A result in the study slot by name is not evidence that the requested new
    specimen is back. Do not remove the old reading from the patient's record.
    The held item retains the identity of the specific ordered/pending sample.
    """
    family = state["family_state"]
    held = family.get("deferred_orders") or []
    if not held:
        return []
    if not any(item.get("after_result") in collection.OWNED for item in held):
        return family_engine._release_due_orders(state)
    eligible, blocked, proof = [], [], {}
    now = state["sim_time"]
    for item in held:
        study = item.get("after_result")
        if study not in collection.OWNED:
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


class DevelopmentEncounter:
    """An opt-in test-room encounter, with transactional specimen provenance.

    An unsuccessful collection or publication discards the entire working
    encounter (including ledger, shadow, time, and pending results). It does
    not retry using legacy measurements. A failure stops this attempt.
    """
    def __init__(self, variant, *, generation=None):
        _require(pilot_acceptance.family_of(variant) == "gi_bleed", "NOT_A_GI_ENCOUNTER")
        self.generation = generation if generation is not None else uuid4().hex
        self._encounter = pilot_acceptance.Encounter(variant)
        self._encounter.shadow = runtime_shadow.ShadowSession.start(
            self._encounter.state,
            environ={runtime_shadow.FLAG: runtime_shadow.MODE_SHADOW_COMPARE},
            generation=self.generation,
        )
        session = self._encounter.shadow
        _require(session is not None and not session.failures and not session.gaps,
                 "NO_VALID_GI_CORE_SESSION")
        self.specimens = {}
        self.halted = None

    @property
    def encounter(self):
        return self._encounter

    @property
    def state(self):
        return self._encounter.state

    def order(self, text):
        _require(self.halted is None, "DEVELOPMENT_ENCOUNTER_HALTED")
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
            return _release_for_exact_specimen(state, journal, created)

        try:
            working._development_bundle_executor = _bind_collection(collect, release_due_orders)
            entry = working.order(text)
            del working._development_bundle_executor
            _require(not session.failures and not session.gaps, "CORE_SESSION_HAS_UNRESOLVED_GAPS")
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
            # Availability is not proof of cognition: do not write a known-at
            # minute. Record only what could actually be read at this decision.
            entry["development_laboratory"] = {
                "decision_minute": start,
                "released_history_before_decision": list(before_ids),
                "current_results_before_decision": latest_before,
                "collected": list(created),
                "available_after_response": [
                    key for key, item in journal.items() if item["released_at_min"] is not None],
                "knowledge_not_inferred": True,
            }
        except Exception as exc:
            self.halted = str(exc)
            raise
        self._encounter = working
        self.specimens = journal
        return entry
