"""Explicit support coordinates at the actual GI transaction boundary.

These are not another physiology engine. The overload assessment reads the
existing core V/L/G/P and its active profile. Assisted settings are from the
executed-but-private receipt state; no spontaneous RR is presented as imposed
ventilation. Unsupported coupling refuses the entire turn, with evidence.
"""
import math

from laboratory_route.collection import CollectionRefused


class SupportRefused(CollectionRefused):
    def __init__(self, reason, evidence):
        super().__init__(reason)
        self.evidence = evidence


def _positive(value):
    return (not isinstance(value, bool) and isinstance(value, (float, int))
            and math.isfinite(value) and value > 0)


def ventilation_coordinates(state):
    family = state["family_state"]
    settings = state["treatments"]
    mode = ("INVASIVE" if family.get("invasive") else
            "NIV" if family.get("niv") else
            "BAG_MASK" if family.get("bag_mask") else "SPONTANEOUS")
    rate = settings.get("ventilator_rate_per_min")
    tidal = settings.get("ventilator_tidal_volume_ml")
    # NOT alveolar ventilation: dead-space and actual delivered volumes are
    # not declared. A pressure prescription is not a delivered tidal volume.
    commanded_minute_volume = (rate * tidal / 1000.0 if _positive(rate) and _positive(tidal)
                               and mode == "INVASIVE" else None)
    return {
        "support": mode, "fio2_setting": family.get("oxygen_fio2"),
        "mode": settings.get("ventilator_mode") if mode == "INVASIVE" else settings.get("niv_mode"),
        "set_rate_per_min": rate if mode == "INVASIVE" else None,
        "set_tidal_volume_ml": tidal if mode == "INVASIVE" else None,
        "set_peep_cmh2o": settings.get("ventilator_peep_cmh2o") if mode == "INVASIVE" else None,
        "set_ipap_cmh2o": settings.get("niv_ipap_cmh2o") if mode == "NIV" else None,
        "set_epap_cmh2o": settings.get("niv_epap_cmh2o") if mode == "NIV" else None,
        "commanded_minute_volume_l_min": commanded_minute_volume,
        "effective_alveolar_ventilation": None,
        "positive_pressure_hemodynamic_effect": None,
        "status": "SPONTANEOUS_CORE_PATH" if mode == "SPONTANEOUS" else "UNCOMMITTED_ASSISTED_SETTINGS",
    }


def require_spontaneous(state, *, session=None, summaries=()):
    evidence = ventilation_coordinates(state)
    if evidence["support"] != "SPONTANEOUS":
        # Exact receipt-driven oxygen-only contrast at the committed boundary.
        # Do not use an assumed setting or date an in-turn release earlier.
        minute = state["sim_time"]
        receipts = [r for r in summaries if r.get("type") in ("niv", "intubation", "ventilator_adjustment")
                    and r.get("fio2_percent") is not None]
        active = state.get("treatments", {}).get("active_orders", {})
        assumed = evidence["support"] == "NIV" and active.get("niv", {}).get("fio2_assumed", False)
        if (session is not None and session.runner.minutes_done == minute and len(receipts) == 1
                and not assumed
                and receipts[0]["fio2_percent"] / 100 == evidence["fio2_setting"]):
            from pilot_acceptance import gi_development_read
            try:
                scenario = session.runner.replay_input().to_dict()["scenario"]
                evidence["fio2_core_probe"] = gi_development_read("assisted_oxygen_probe", scenario, minute, evidence["fio2_setting"])
            except Exception as exc:
                evidence["fio2_core_probe_refused"] = str(exc)
        raise SupportRefused("GI_CORE_SURFACE_VENTILATION_UNRESOLVED", evidence)


def overload_coordinates(state, anchors, profile, witness=None):
    return {
        "volume_ml_eq": state.V, "lung_water": state.L, "gas_exchange_impairment": state.G,
        "pump": state.P, "pump_reserve": anchors.pump_reserve,
        "preload_knee": profile.congestion_preload_knee,
        "lung_water_to_gas_declared": profile.lung_water_to_gas_exchange_gain is not None,
        "gas_to_oxygen_declared": profile.spo2_per_gas_exchange_unit is not None,
        **({"witness": witness, "clinical_validation": False, "legacy_overload_authority": False}
           if witness is not None else {}),
        "status": ("CORE_CONGESTION_COORDINATES_ONLY" if profile.lung_water_to_gas_exchange_gain is not None
                   else "GAS_EFFECT_OF_CONGESTION_UNDECLARED"),
    }


def require_supported_overload(candidate, evidence):
    if evidence.get("legacy_overload_authority") is False:
        if not (evidence["lung_water_to_gas_declared"] and evidence["gas_to_oxygen_declared"]):
            raise SupportRefused("GI_CORE_CONGESTION_WITNESS_INCOMPLETE", evidence)
        if candidate["family_state"].get("transfusion_overload_units"):
            raise SupportRefused("GI_CORE_LEGACY_OVERLOAD_NOT_RETIRED", evidence)
        return
    from family_engine import transfusion_overload
    risk = transfusion_overload(candidate)
    if risk > 0:
        # The legacy flag is a *conflicting risk witness*, not authority to
        # fabricate lung water. GI has no calibrated mapping from that flag.
        raise SupportRefused("GI_CORE_SURFACE_TRANSFUSION_OVERLOAD_UNRESOLVED",
                             {**evidence, "legacy_risk_witness": risk,
                              "status": "UNCOMMITTED_OVERLOAD_RISK_NOT_CORE_DIAGNOSIS"})


def controlled_ventilation_candidate(*, rate_per_min, delivered_tidal_volume_ml,
                                     dead_space_ml, reference_alveolar_l_min,
                                     reference_paco2_mm_hg):
    """Pure dimensional candidate, all inputs explicit; no writer or default.

    The existing core's PaCO2 relation is reference tension divided by
    effective alveolar ventilation relative to reference. This function
    provides that relation for an explicitly controlled, fixed-demand
    synthetic breath model. It does not assert delivered ventilation from a
    pressure setting or represent pressure effects, recruitment or sedation.
    """
    values = (rate_per_min, delivered_tidal_volume_ml, dead_space_ml,
              reference_alveolar_l_min, reference_paco2_mm_hg)
    if not all(_positive(v) for v in values) or dead_space_ml >= delivered_tidal_volume_ml:
        raise CollectionRefused("GI_CONTROLLED_VENTILATION_REQUIRES_EXPLICIT_VALID_INPUTS")
    alveolar = rate_per_min * (delivered_tidal_volume_ml - dead_space_ml) / 1000.0
    relative = alveolar / reference_alveolar_l_min
    return {"alveolar_l_min": alveolar, "relative_ventilation": relative,
            "paco2_mm_hg": reference_paco2_mm_hg / relative,
            "status": "SYNTHETIC_FIXED_DEMAND_CANDIDATE_NOT_RUNTIME_AUTHORITY"}


def has_invasive_adjustment(state, parsed):
    """Recognize only the reader's classes, never reparse the resident's text."""
    return any(a.get("type") == "ventilator_adjustment" or
               (a.get("type") == "respiratory_adjustment" and
                state.get("family_state", {}).get("invasive"))
               for a in parsed.get("actions", []) if isinstance(a, dict))


def validate_assisted_adjustment(state, parsed):
    """Narrow successor to the sealed validator for an active GI ventilator.

    The sealed validator excludes this class in every non-asthma bank case.
    Reuse its actual setting bounds and active-order completion, but do not
    pretend the patient has asthma. Mixed treatment or investigation bundles
    are not supported by this successor; refuse before any effect.
    """
    from active_order_context import complete_active_order
    from family_engine import _number, _validate

    actions = parsed.get("actions") or []
    if (state.get("engine_family") != "gi_bleed" or
            not state.get("family_state", {}).get("invasive") or parsed.get("clarification") or
            any(not isinstance(a, dict) or a.get("after_result") for a in actions)):
        return None, "GI assisted adjustment requires an active invasive source."
    adjustments = [a for a in actions if has_invasive_adjustment(state, {"actions": [a]})]
    reassess = [a for a in actions if a.get("type") == "reassessment"]
    if len(adjustments) != 1 or len(reassess) > 1 or len(adjustments) + len(reassess) != len(actions):
        return None, "GI assisted adjustment requires a separate, unambiguous settings order."
    a, error = complete_active_order(state, adjustments[0])
    if error:
        return None, error
    if (a.get("type") != "ventilator_adjustment" or not a.get("ventilator_mode")
            or not _number(a.get("fio2_percent"), 21, 100)
            or not _number(a.get("peep_cmh2o"), 0, 20)
            or any(a.get(key) is not None and not _number(a[key], lo, hi) for key, lo, hi in
                   (("tidal_volume_ml", 200, 900), ("tidal_ml_per_kg", 3, 12),
                    ("rate_per_min", 4, 35), ("flow_l_per_min", 20, 120)))):
        return None, "GI assisted adjustment requires valid explicit ventilator settings."
    checked = []
    if reassess:
        checked, error = _validate(state, {"actions": reassess})
        if error:
            return None, error
    return [a, *checked], None


def split_assisted_bundle(state, parsed, *, text="", weight_waiting=(), enabled=False):
    """Preserve the sealed splitting pipeline except the narrow declared successor."""
    import order_pipeline
    if not enabled or not has_invasive_adjustment(state, parsed):
        return order_pipeline.split_bundle(state, parsed, text=text, weight_waiting=weight_waiting)
    # No in-bundle delay/held orders or weight resolution can be bypassed.
    if weight_waiting:
        raise CollectionRefused("GI_ASSISTED_ADJUSTMENT_WEIGHT_UNRESOLVED")
    _, error = validate_assisted_adjustment(state, parsed)
    if error:
        raise CollectionRefused(error)
    return {"run": list(parsed["actions"]), "held": [], "refused": [],
            "unreadable": [], "question": None}


def normalize_assisted_bundle(state, parsed):
    """Resolve active settings once, keeping the reader's ledger identity."""
    if not has_invasive_adjustment(state, parsed):
        return parsed
    normalized, error = validate_assisted_adjustment(state, parsed)
    if error:
        raise CollectionRefused(error)
    return {**parsed, "actions": normalized}
