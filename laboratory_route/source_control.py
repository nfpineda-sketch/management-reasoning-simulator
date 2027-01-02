"""Development-only handoff of the endoscopy eligibility inputs.

Keep the existing logistics rule and its thresholds, but give it a dedicated
view of the common-core state at the decision minute. The procedure's existing
completion timestamp is the next minute. The view is not the patient state:
only logistical outputs can cross back. No new procedure timing, clinical
threshold, or physiological calculation is provided here.
"""
from copy import deepcopy

import family_engine
from laboratory_route import collection

_FIELDS = ("endoscopy_at", "endoscopy_retry_at", "endoscopy_deferral_reported",
           "procedure_events")


def due(state):
    f = state["family_state"]
    if f.get("endoscopy_at") is not None:
        return False
    call = next((c for c in f["consultations"] if c["service"] == "gastroenterology"), None)
    if call is None:
        return False
    g = family_engine.GI_BLEED
    return state["sim_time"] + 1 >= max(
        call["time_min"] + g["endoscopy_after_consult_min"], f.get("endoscopy_retry_at", 0))


def decide(state, session, generation, *, allow_unsettled=False):
    """Call only at a due check, before the existing minute step.

    The rule examines current (not future) core physiology and the current
    logistical pending-blood flag. A completed procedure or retry schedule
    prevents any duplicate execution inside the subsequent legacy minute.
    No procedure is fabricated when the existing rule defers it.
    """
    if not due(state):
        return None
    minute, core, derived, digest = collection._exact_minute(state, session, generation, allow_unsettled=allow_unsettled)
    if not derived.get("pulse_present"):
        raise collection.CollectionRefused("SOURCE_CONTROL_NO_CORE_PULSE")
    sbp = derived["sbp"]
    hb = core.hb
    if sbp is None or hb is None:
        raise collection.CollectionRefused("SOURCE_CONTROL_CORE_INPUT_MISSING")
    f = state["family_state"]
    view = deepcopy(state)
    view["observable"]["sbp"] = sbp
    view["family_state"]["hemoglobin"] = hb
    family_engine._endoscopy_minute(view)
    result = view["family_state"]
    # The scope of the original logistics function is itself checked: only
    # its named outputs may be transported back to the working encounter.
    for name in _FIELDS:
        if name in result:
            f[name] = deepcopy(result[name])
    if due(state):
        raise collection.CollectionRefused("SOURCE_CONTROL_DID_NOT_RESOLVE_OR_DEFER")
    return {"decision_minute": minute, "core_state_digest": digest,
            "source": "COMMON_CORE_DEVELOPMENT", "core_sbp": sbp, "core_hb": hb,
            "legacy_sbp": state["observable"]["sbp"], "legacy_hb": f["hemoglobin"],
            "blood_pending": f["pending_blood_units"],
            "completed_at": f.get("endoscopy_at"), "retry_at": f.get("endoscopy_retry_at")}
