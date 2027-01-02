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
    return any(a.get("type") in {"ventilator_adjustment", "extubation"} or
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
    if adjustments[0].get("type") == "extubation":
        a = adjustments[0]
        # Only a directly declared post-withdrawal setting. This is an
        # experimental execution boundary, not a readiness assessment.
        if (a.get("post_stop_fio2") != 0.21 or a.get("device") != "Room air"
                or not reassess or not reassess[0].get("delay_min")):
            return None, "GI extubation requires explicit room air and a timed reassessment."
        from family_engine import airway_pharmacology
        import analgesia
        f = state["family_state"]
        if (airway_pharmacology.sedated_now(f) or airway_pharmacology.paralysed(f)
                or f.get("sedation_bp_drop") or any(analgesia.sedation(state))):
            return None, "GI extubation with unresolved pharmacology is not represented."
        effects = f.get("common_core_airway_drug_reading", {}).get("active", {})
        if f.get("common_core_active_infusions"):
            return None, "GI withdrawal while an infusion is running is not represented."
        if f.get("common_core_airway_drug_reading", {}).get("pharmacological_assessment_unknown"):
            return None, "GI withdrawal with unassessed modeled drug effects is not represented."
        if effects.get("motor_block") or effects.get("hypnosis"):
            return None, "GI withdrawal while motor or hypnotic effects are observed is not represented."
        checked, error = _validate(state, {"actions": reassess})
        return (None, error) if error else ([a, *checked], None)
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
    if (enabled and state.get("family_state", {}).get("common_core_active_infusions")
            and any(a.get("type") == "infusion_adjustment" for a in parsed.get("actions", []))):
        # The sealed generic adjustment resolver knows the legacy pressors,
        # not this separate delivered infusion. Never stop a different drug.
        raise CollectionRefused("GI_INFUSION_NAME_EXPLICITLY_REQUIRED")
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


def withdraw_invasive(state, action):
    """Log the executed withdrawal; the runner alone changes breathing."""
    from copy import deepcopy
    f, tr = state["family_state"], state["treatments"]
    if (not f.get("invasive") or action.get("post_stop_fio2") != 0.21
            or action.get("device") != "Room air"):
        raise CollectionRefused("GI_INVASIVE_WITHDRAWAL_REQUIRES_EXPLICIT_SOURCE_AND_SETTING")
    f.update(invasive=False, niv=False, bag_mask=False, oxygen_fio2=action["post_stop_fio2"], oxygen_device=action["device"])
    # The previous visible-effort fatigue clock has no validated meaning
    # after externally delivered breaths. Do not resume its stale counter.
    f["common_core_airway_withdrawal_at"] = state["sim_time"]
    f.pop("high_load_min", None)
    f.pop("respiratory_load", None)
    tr.update(invasive_ventilation=False, niv=False, bag_mask=False, oxygen=False,
              oxygen_device=action["device"], oxygen_flow_lpm=0)
    for key in tuple(tr):
        if key.startswith("ventilator_"):
            del tr[key]
    for key in ("ventilator_adjustment", "intubation", "niv", "oxygen"):
        tr.get("active_orders", {}).pop(key, None)
    tr.setdefault("order_history", []).append(deepcopy(action))
    return {"type": "extubation", "label": "Invasive ventilation withdrawn to room air",
            "post_stop_fio2": action["post_stop_fio2"], "device": action["device"],
            "duration_min": 0}


def parse_explicit_withdrawal(text):
    """One declared command for the experimental ordinary route only.

    A full match is intentional: do not reinterpret plans, questions,
    conditional instructions, or a bundle that contains another treatment.
    The ordinary reasoning gate and ledger remain responsible for execution.
    """
    import re
    match = re.fullmatch(r"\s*Extubate to room air\.\s*Reassess in ([1-9][0-9]{0,2}) minutes?\.\s*", text, re.I)
    if not match:
        return None
    delay = int(match[1])
    if delay > 120:
        return None
    return {"actions": [{"type": "extubation", "post_stop_fio2": .21, "device": "Room air"},
                        {"type": "reassessment", "delay_min": delay}],
            "raw_text": text, "clarification": None,
            "recognized_future_actions": [], "future_details": []}


AIRWAY_PHARMACOLOGY_KINDS = frozenset({"procedural_sedation", "neuromuscular_blockade", "sedation_infusion"})


def require_unaffected_airway(state):
    """Retire the inherited airway clock only on the represented subdomain.

    Never allow an existing legacy effect to disappear because a new reader
    was selected. Drug dynamics are not covered by delivered-breath witnesses.
    """
    import analgesia
    f = state["family_state"]
    if (f.get("sedation_at") is not None or f.get("paralysis_until") is not None
            or f.get("sedation_infusion") or f.get("sedation_bp_drop")
            or f.get("ketamine_mg") or f.get("morphine_mg")
            or f.get("morphine_relief") or f.get("morphine_preload_drop")
            or any(analgesia.sedation(state))):
        raise CollectionRefused("GI_CORE_AIRWAY_PHARMACOLOGY_WITNESS_REQUIRED")


def refuse_unrepresented_airway_orders(parsed):
    for action in parsed.get("actions", ()):
        if action.get("type") in AIRWAY_PHARMACOLOGY_KINDS:
            raise CollectionRefused("GI_CORE_AIRWAY_PHARMACOLOGY_NOT_REPRESENTED:" + action["type"])


def airway_effect_observation(mirrored, witnesses_by_order, minute, *, delivered_support):
    """Experimental receipt-owned effect history, NOT drug kinetics or authority.

    Each witness declares an *observed* post-receipt onset and resolution, in
    encounter minutes. No duration, dose-response, pressure effect, analgesia
    or spontaneous breathing is inferred. A missing resolution remains open.
    In particular, absence of movement cannot prove unconsciousness.
    """
    if type(minute) is not int or minute < 0:
        raise CollectionRefused("GI_AIRWAY_EFFECT_MINUTE_INVALID")
    # This port consumes the existing runner's *delivered* state reading,
    # not the ventilator order or an AssistedVentilation contributor.
    if delivered_support is not None and (
            not isinstance(delivered_support, dict)
            or not str(delivered_support.get("source_key") or "").startswith("intervention:")
            or not _positive(delivered_support.get("alveolar_l_min"))
            or not _positive(delivered_support.get("relative_venous_return"))):
        raise CollectionRefused("GI_AIRWAY_EFFECT_REQUIRES_DELIVERED_CORE_READING")
    axes = {"hypnosis": [], "motor_block": [], "analgesia": []}
    seen = set()
    for event in mirrored:
        if event.kind not in AIRWAY_PHARMACOLOGY_KINDS or event.minute > minute:
            continue
        identity = event.ledger_order_id
        witness = witnesses_by_order.get(identity)
        receipt, action = event.receipt, event.action
        # A stop order is a logistical event, not evidence of recovery.
        if (event.kind == "sedation_infusion" and action.get("operation") == "stop"):
            if (not identity or identity in seen or receipt.get("type") != event.kind or not receipt.get("label")
                    or not action.get("agent") or receipt.get("agent") != action["agent"]):
                raise CollectionRefused("GI_AIRWAY_EFFECT_SETTLED_RECEIPT_REQUIRED")
            seen.add(identity)
            continue
        permitted = ({"motor_block"} if event.kind == "neuromuscular_blockade" else
                     {"hypnosis"} if event.kind == "procedural_sedation" else
                     {"hypnosis", "analgesia"})
        if (not identity or identity in seen or receipt.get("type") != event.kind
                or not receipt.get("label") or not action.get("agent")
                or receipt.get("agent") != action["agent"]
                or not isinstance(witness, dict)
                or set(witness) != {"axis", "observed_onset_min", "observed_resolution_min"}
                or witness["axis"] not in permitted):
            raise CollectionRefused("GI_AIRWAY_EFFECT_SETTLED_RECEIPT_AND_WITNESS_REQUIRED")
        start, stop = witness["observed_onset_min"], witness["observed_resolution_min"]
        if (type(start) is not int or start < event.minute
                or (stop is not None and (type(stop) is not int or stop <= start))):
            raise CollectionRefused("GI_AIRWAY_EFFECT_OBSERVATION_BOUNDARY_INVALID")
        seen.add(identity)
        status = "NOT_YET_OBSERVED" if minute < start else (
            "OBSERVED_RESOLVED" if stop is not None and minute >= stop else "OBSERVED_ACTIVE")
        axes[witness["axis"]].append({"order_id": identity, "status": status,
                                      "observed_onset_min": start, "observed_resolution_min": stop})
    active = {axis: any(row["status"] == "OBSERVED_ACTIVE" for row in rows)
              for axis, rows in axes.items()}
    return {
        "minute": minute, "effects": axes, "active": active,
        "consciousness_assessment": ("OBSCURED_BY_HYPNOSIS" if active["hypnosis"] else
                                    "MOTOR_RESPONSE_UNASSESSABLE_AWARENESS_UNKNOWN" if active["motor_block"]
                                    else "NO_ACTIVE_DECLARED_HYPNOSIS_OR_BLOCK"),
        "pain_assessment": ("BEHAVIORAL_RESPONSE_UNASSESSABLE" if active["motor_block"] or active["hypnosis"]
                            else "NOT_INFERRED_FROM_AIRWAY_EFFECTS"),
        "ventilation": ("EXPLICIT_DELIVERED_SUPPORT" if delivered_support is not None else
                        "SPONTANEOUS_DURING_BLOCK_UNREPRESENTED" if active["motor_block"] else
                        "NO_DELIVERED_SUPPORT_DECLARED"),
        "hemodynamic_effect": None, "spontaneous_drive_effect": None,
        "clinical_validation": False,
        "runtime_authority": False,
    }


def validate_candidate_drug_bundle(state, parsed, adapter):
    """Separate supported boluses/infusion transitions, with the normal validator and ledger.

    A witnessed effect is neither a dose model nor an indication to give it.
    Restrict to established invasive support, IV delivery, no delayed or
    simultaneous medication, fixed authored observations, and reassessment.
    """
    actions = parsed.get("actions", [])
    if (state.get("family_state", {}).get("common_core_active_infusions")
            and any(a.get("type") == "infusion_adjustment" for a in actions)):
        raise CollectionRefused("GI_INFUSION_NAME_EXPLICITLY_REQUIRED")
    # Legacy opioid analgesia also carries a preload effect and can have
    # central effects below a categorical sedation threshold; neither may
    # silently coexist with this pharmacodynamic witness port.
    if any(a.get("type") == "opioid_analgesia" for a in actions):
        raise CollectionRefused("GI_OPIOID_PRELOAD_AND_ANALGESIA_NOT_REPRESENTED")
    drug = [a for a in actions if a.get("type") in AIRWAY_PHARMACOLOGY_KINDS]
    if not drug:
        return
    if not getattr(adapter, "pharmacology_by_order", None):
        refuse_unrepresented_airway_orders(parsed)
    if (len(drug) != 1 or len(actions) != 2 or
            sum(a.get("type") == "reassessment" and bool(a.get("delay_min")) for a in actions) != 1
            or not state["family_state"].get("invasive")):
        raise CollectionRefused("GI_DRUG_REQUIRES_SEPARATE_SUPPORTED_BOLUS_AND_REASSESSMENT")
    from glucose_rescue import line_model
    if line_model(state["family_state"]):
        raise CollectionRefused("GI_DRUG_ACCESS_MODEL_NOT_REPRESENTED")
    try:
        if drug[0]["type"] == "sedation_infusion":
            active = state["family_state"].get("common_core_active_infusions", {}).get(drug[0].get("agent"))
            return adapter.infusion_transition(drug[0], active)
        return adapter.drug_witness(drug[0], state["sim_time"])
    except (ValueError, TypeError) as exc:
        raise CollectionRefused(str(exc)) from exc


def execute_candidate_drug(state, action, adapter):
    """Settle only logistics. No inherited drug effect or offset clock runs."""
    from copy import deepcopy
    if action["type"] == "sedation_infusion":
        return execute_candidate_infusion(state, action, adapter)
    try:
        writer = adapter.drug_witness(action, state["sim_time"])
    except (ValueError, TypeError) as exc:
        raise CollectionRefused(str(exc)) from exc
    summary = {k: action[k] for k in ("type", "agent", "dose_mg", "route")}
    summary.update(label=f"{writer.agent}: witnessed bolus administered (experimental)",
                   source="COMMON_CORE_EXPLICIT_AIRWAY_WITNESS", duration_min=0)
    tr = state["treatments"]
    tr.setdefault("administered_medications", []).append({
        **{k: summary[k] for k in ("agent", "dose_mg", "route")},
        "time_min": state["sim_time"], "order_id": writer.id, "source": summary["source"]})
    tr.setdefault("order_history", []).append(deepcopy(action))
    return summary


def execute_candidate_infusion(state, action, adapter):
    """A settled delivery-state transition, with no invented drug kinetics."""
    from copy import deepcopy
    family, tr = state["family_state"], state["treatments"]
    running = family.setdefault("common_core_active_infusions", {})
    agent = action["agent"]
    previous = running.get(agent)
    try:
        spec, target, exact = adapter.infusion_transition(action, previous)
    except (ValueError, TypeError) as exc:
        raise CollectionRefused(str(exc)) from exc
    identity = action["_order_id"]
    op = action["operation"]
    episode = identity if previous is None else previous["episode_id"]
    if op == "stop":
        del running[agent]
    else:
        running[agent] = {"order_id": identity, "episode_id": episode, "exact_key": exact,
                          "rate": spec["action"]["rate"], "units": spec["action"]["units"]}
    kinetic = "kinetics" in spec
    source = "COMMON_CORE_DECLARED_PKPD" if kinetic else "COMMON_CORE_EXPLICIT_AIRWAY_WITNESS"
    summary = {**spec["action"], "target_order_id": target, "episode_id": episode,
               "label": f"{agent}: {'modeled' if kinetic else 'witnessed'} infusion {op} receipt (experimental)",
               "source": source, "duration_min": 0}
    tr.setdefault("common_core_infusion_receipts", []).append(
        {**summary, "order_id": identity, "time_min": state["sim_time"]})
    tr.setdefault("order_history", []).append(deepcopy(action))
    tr["sedation_infusion"] = bool(running)
    return summary


def drug_course_reading(course, state):
    """Read the actual replayed core state and its source-owned observations.

    No medication state exists merely because a prescription was written.
    The core's minute records, not this surface, propagate drive and filling.
    """
    writers = [c for c in course.contributors
               if getattr(c, "type_name", None) in ("gi_explicit_airway_drug_witness_v1",
                                                       "gi_explicit_airway_infusion_witness_v1", "gi_declared_kinetic_infusion_v1")
               and c.start_minute < state.minute]
    if not writers:
        return None
    rows, reports, analgesia_history = [], [], False
    for writer in writers:
        values = writer.observed_at(state.minute)
        reading = {"order_id": writer.id, "agent": writer.agent,
                   "central_drive_loss": values[0], "vascular_tone_load": values[1],
                   "hypnosis": values[2], "motor_block": values[3], "analgesia": values[4]}
        if writer.type_name in ("gi_explicit_airway_infusion_witness_v1", "gi_declared_kinetic_infusion_v1"):
            transition = writer.segment_at(state.minute)
            score = writer.observation_at(state.minute)[5]
            if score is not None:
                reports.append(score)
            reading.update(transition_order_id=transition[0], operation=transition[2],
                           infusion_running=transition[2] != "stop", pain_report=score,
                           rate=transition[3], units=transition[4],
                           venous_preload_effect=None)
            if writer.type_name == "gi_declared_kinetic_infusion_v1":
                reading.update(concentration_mg_l=writer.concentration_at(state.minute),
                    effect_model="DECLARED_ONE_COMPARTMENT_EMAX",
                    hypnosis=None, motor_block=None, analgesia=None)
            # Only consumed rows count, never a future observation.
            analgesia_history |= writer.analgesia_observed_through(state.minute)
        else:
            analgesia_history |= any(row[4] for row in writer.rows[:state.minute - writer.start_minute])
        rows.append(reading)
    flags = {key: any(row[key] for row in rows) for key in ("hypnosis", "motor_block", "analgesia")}
    kinetic = any("concentration_mg_l" in row for row in rows)
    if kinetic:
        flags = {key: None for key in flags}
    if flags["motor_block"] and state.assisted_support is None:
        raise CollectionRefused("GI_DRUG_SPONTANEOUS_BREATHING_DURING_BLOCK_UNREPRESENTED")
    if len(reports) > 1:
        raise CollectionRefused("GI_DRUG_MULTIPLE_PAIN_REPORTS_NOT_REPRESENTED")
    if reports and (flags["hypnosis"] or flags["motor_block"]):
        raise CollectionRefused("GI_DRUG_PAIN_REPORT_NOT_ASSESSABLE")
    result = {"source": "COMMON_CORE_DECLARED_PKPD" if kinetic else "COMMON_CORE_EXPLICIT_AIRWAY_WITNESS", "effects": rows,
              "active": flags, "central_availability": state.aux.central_availability,
              "vasodilatory_burden": state.aux.vasodilatory_burden,
              "clinical_validation": False, "readiness_for_extubation": None}
    if kinetic:
        result["pharmacological_assessment_unknown"] = True
    if any("infusion_running" in row for row in rows) or analgesia_history:
        result.update(pain_report=reports[0] if reports else None, analgesia_history=analgesia_history)
    return result


def reconcile_infusion_delivery(candidate, reading):
    """Clinical logistics and actual core-replayed delivery must agree."""
    keys = ("order_id", "episode_id", "rate", "units")
    logged = candidate["family_state"].get("common_core_active_infusions", {})
    expected = {row["agent"]: {"order_id": row["transition_order_id"],
                              "episode_id": row["order_id"],
                              "rate": row["rate"], "units": row["units"]}
                for row in (reading or {}).get("effects", []) if row.get("infusion_running")}
    if {agent: {k: data.get(k) for k in keys} for agent, data in logged.items()} != expected:
        raise CollectionRefused("GI_INFUSION_DELIVERED_BOUNDARY_MISMATCH")
    if bool(logged) != bool(candidate["treatments"].get("sedation_infusion")):
        raise CollectionRefused("GI_INFUSION_DELIVERED_BOUNDARY_MISMATCH")
