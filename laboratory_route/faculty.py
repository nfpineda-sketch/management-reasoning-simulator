"""Use the existing faculty laboratory with the transactional GI successor.

No app import. Its normal factory is unchanged; only the standalone launcher
passes this factory after the existing faculty laboratory gate accepts.
"""
from copy import deepcopy

from candidate_lab import LabRefused
from candidate_lab.session import LabSession
from laboratory_route import SPECIMEN
from laboratory_route.collection import CollectionRefused
from laboratory_route.encounter import DevelopmentEncounter


def _encounter(case):
    try:
        return DevelopmentEncounter(case, bound_tone=True, core_source_control=True)
    except CollectionRefused as exc:
        raise LabRefused(str(exc)) from exc


class FacultySession(LabSession):
    def __init__(self, case_id):
        super().__init__(case_id, encounter_factory=_encounter)

    def order(self, text):
        try:
            return super().order(text)
        except CollectionRefused as exc:
            raise LabRefused(str(exc)) from exc

    def route_evidence(self):
        return {
            "status": "GI_DEVELOPMENT_ROUTE_NOT_RUNTIME_AUTHORITY",
            "specimens": deepcopy(self.enc.specimens),
            "source_checks": [deepcopy(check) for turn in self.enc.entries
                              for check in turn.get("development_source_control", ())],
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
    st.caption("Common-core collection and source eligibility, in this development encounter only. "
               "Not a live authority grant or clinical validation. Blood gases remain outside the route.")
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
    if evidence["source_checks"]:
        st.table(evidence["source_checks"])
    st.caption("A released result is available to the learner; it is not evidence that the learner understood it.")
