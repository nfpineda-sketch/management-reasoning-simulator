"""Use the existing faculty laboratory with the transactional GI successor.

The normal comparison factory is unchanged; the explicit gi-core mode of
the application's guarded faculty laboratory uses this same factory.
"""
from copy import deepcopy

from candidate_lab import LabRefused
from candidate_lab.session import LabSession
from laboratory_route import AVAILABILITY, SPECIMEN
from laboratory_route.collection import CollectionRefused, OWNED, classify_gaps
from laboratory_route.encounter import DevelopmentEncounter


def _encounter(case):
    try:
        return DevelopmentEncounter(case, bound_tone=True, core_source_control=True,
                                    require_certified=True, core_hb_minute=True)
    except CollectionRefused as exc:
        raise LabRefused(str(exc)) from exc


class FacultySession(LabSession):
    def __init__(self, case_id):
        super().__init__(case_id, encounter_factory=_encounter)
        self._route_refused = False

    def order(self, text):
        return self._atomic(lambda: super(FacultySession, self).order(text))

    def activity(self, label, minutes):
        def perform():
            self.require_configuration()
            before_gaps = list(self.enc.shadow.gaps)
            entry = self.enc.activity(label, minutes)
            return {
                "entry_type": "information_activity", "text": str(label),
                "activity_started_at_min": entry["started_at_min"],
                "activity_ended_at_min": entry["ended_at_min"],
                "executed": bool(entry["elapsed_min"]), "orders": [],
                "core_minute": self.core_minute,
                "unrepresented_by_the_core": [gap for gap in self.enc.shadow.gaps
                                               if gap not in before_gaps],
                "clock_problems": self.clock_problems(), "panel": self.panel(),
                "not_a_resident_order": True,
            }
        return self._atomic(perform)

    def _atomic(self, operation):
        if self._route_refused:
            raise LabRefused("GI_DEVELOPMENT_ENCOUNTER_PAUSED")
        # The encounter replaces these objects only after a valid turn.
        # Retain their original identity until the faculty reader accepts
        # the result as well, so a presentation error cannot commit a turn.
        original, original_specimens = self.enc.encounter, self.enc.specimens
        original_activities = list(self.enc.activities)
        try:
            return operation()
        except CollectionRefused as exc:
            self._route_refused = True
            self.enc._encounter, self.enc.specimens = original, original_specimens
            self.enc.activities = original_activities
            raise LabRefused(str(exc)) from exc
        except LabRefused:
            self._route_refused = True
            self.enc._encounter, self.enc.specimens = original, original_specimens
            self.enc.activities = original_activities
            raise
        except Exception as exc:
            # The transactional encounter has already refused publication.
            # Expose a technical failure, never an unexpected traceback's
            # contents or a clinical outcome.
            self._route_refused = True
            self.enc._encounter, self.enc.specimens = original, original_specimens
            self.enc.activities = original_activities
            raise LabRefused(f"GI_DEVELOPMENT_TECHNICAL_FAILURE: {type(exc).__name__}") from exc

    def route_evidence(self):
        # These are actual scheduler entries, not a reconstruction from the
        # order text or the last result under the same study name.
        waiting = []
        for item in self.enc.state["family_state"].get("deferred_orders") or ():
            if item.get("after_result") not in OWNED:
                continue
            identity = item.get("development_specimen_id")
            record = self.enc.specimens.get(identity)
            reading = record["collection"]["reading"] if record is not None else None
            waiting.append({
                "specimen_id": identity, "diagnostic_type": item["after_result"],
                "requested_at_min": item["requested_at_min"],
                "order_type": item["action"].get("type"),
                "order_label": item["action"].get("agent") or item["action"].get("fluid_type")
                               or item["action"].get("device"),
                "available_at_min": reading[AVAILABILITY]["minute"] if reading is not None else None,
                "status": "HELD_FOR_SPECIMEN" if reading is not None else "SPECIMEN_IDENTITY_UNRESOLVED",
            })
        timeline = sorted([*self.enc.entries, *self.enc.activities],
                          key=lambda t: t.get("decision_time_min", t.get("started_at_min", 0)))
        return {
            "status": "GI_DEVELOPMENT_ROUTE_NOT_RUNTIME_AUTHORITY",
            "legacy_comparison": "NOT_PERFORMED_GI_APPLICATION_ROUTE",
            "specimens": deepcopy(self.enc.specimens),
            "source_checks": [deepcopy(check) for turn in timeline
                              for check in turn.get("development_source_control", ())],
            "decision_information": [deepcopy(turn["development_laboratory"])
                                     for turn in self.enc.entries
                                     if "development_laboratory" in turn],
            "information_activities": deepcopy(self.enc.activities),
            "hemoglobin_minutes": [deepcopy(reading) for turn in timeline
                                    for reading in turn.get("development_hb_minutes", ())],
            "hemoglobin_minute_source": "COMMON_CORE_DEVELOPMENT",
            "observation_logistics": classify_gaps(self.enc.shadow)[0],
            "core_surface_minutes": [deepcopy(reading) for turn in timeline
                                     for reading in turn.get("development_core_surface", ())],
            "specimen_linked_pending": waiting,
            "specimen_linked_execution": [
                {**deepcopy(summary["specimen_release"]), "order_type": summary.get("type"),
                 "order_label": summary.get("label")}
                for turn in timeline for summary in turn.get("action_summaries", ())
                if summary.get("specimen_release") is not None
            ],
            "halted": bool(self.enc.halted or self._route_refused),
            "untransferred_gas_studies": [
                {"study": summary.get("diagnostic_type"),
                 "collected_at": (summary.get("result") or {}).get("collected_at_min"),
                 "status": "NOT_TRANSFERRED_COUPLED_GAS_PANEL"}
                for turn in self.enc.entries for summary in turn.get("action_summaries", ())
                if (summary.get("common_core_collection") or {}).get("status")
                == "NOT_TRANSFERRED_COUPLED_GAS_PANEL"
            ],
            "knowledge_not_inferred": True,
        }

    def dossier(self, path_id="interactive"):
        data = super().dossier(path_id)
        data["development_gi_route"] = self.route_evidence()
        return data


def render(st, session):
    """Only read the transactional evidence, no calculations or substitutions."""
    evidence = session.route_evidence()
    st.subheader("GI development route: actual specimens and source decisions")
    st.caption("Common-core haemoglobin, vital signs and capillary refill at each minute, collection and source eligibility, in this development encounter only. "
               "Not a live authority grant or clinical validation. Blood gases remain outside the route. "
               "The legacy comparison snapshot is not calculated in this route; no match is inferred.")
    rows = []
    for identity, item in evidence["specimens"].items():
        reading = item["collection"]["reading"]
        # A collected result must not travel to the visible table before release.
        available = item["released_result"]
        rows.append({"Specimen": identity, "Study": item["diagnostic_type"],
                     "Collected at": reading[SPECIMEN]["minute"],
                     "Released at": item["released_at_min"],
                     "Available result": str(available) if available is not None else "Pending"})
    if rows:
        st.table(rows)
    else:
        st.caption("No owned specimens have been collected.")
    waiting = evidence["specimen_linked_pending"]
    released = evidence["specimen_linked_execution"]
    if waiting or released:
        st.subheader("Specimen-linked treatment status")
        # No value from a pending specimen reaches this table either.
        st.table([{"Treatment": item["order_label"] or item["order_type"],
                   "Study": item["diagnostic_type"], "Specimen": item["specimen_id"],
                   "Result due/available": item["available_at_min"],
                   "Executed at": None, "Status": item["status"]}
                  for item in waiting] +
                 [{"Treatment": item["order_label"] or item["order_type"],
                   "Study": item["diagnostic_type"], "Specimen": item["specimen_id"],
                   "Result due/available": item["available_at_min"],
                   "Executed at": item["executed_at_min"], "Status": "EXECUTED"}
                  for item in released])
    if evidence["observation_logistics"]:
        st.caption("Monitoring was recorded as observation logistics, not a physiological intervention. The raw mapping gap is retained in the evidence.")
    if evidence["source_checks"]:
        st.table(evidence["source_checks"])
    if evidence["untransferred_gas_studies"]:
        st.warning("Blood gas requested: the coupled panel is outside common-core authority. "
                   "No arterial or venous gas is inferred from PaCO₂ alone.")
        st.table(evidence["untransferred_gas_studies"])
    st.caption("A released result is available to the learner; it is not evidence that the learner understood it.")
