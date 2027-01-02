"""Read exact minute boundaries through the existing common-core replay.

A cached prefix holds only the receipts actually accepted so far. It is
invalidated on any receipt or mapped source/oxygen change. Numerical states
beyond the next minute are private optimization, never published. Each
consumed state must match the final settled episode before commit.
"""
from copy import deepcopy
import math
from pilot_acceptance import gi_development_read

from laboratory_route import collection, minute_hb, surface, support


def circulation_reading(state):
    v = state.V
    value = gi_development_read("legacy_load_from_core_volume", v)
    if value is None or not math.isfinite(value):
        raise collection.CollectionRefused("GI_CORE_VOLUME_READING_UNAVAILABLE")
    return {"volume_ml_eq": v, "circulation": value}


def glucose_reading(state):
    value = state.glucose
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
        raise collection.CollectionRefused("GI_CORE_GLUCOSE_READING_UNAVAILABLE")
    return value


def display_reading(derived, state, anchors, profile, congestion_witness=None, *, explicit_airway=False):
    reading = surface.core_readings(derived)
    reading["glucose_mg_dl"] = int(round(glucose_reading(state)))
    reading["overload_coordinates"] = support.overload_coordinates(state, anchors, profile, congestion_witness)
    delivered = getattr(state, "assisted_support", None)
    if delivered is not None:
        reading["assisted_delivery"] = {**delivered.to_dict(), "alveolar_l_min": delivered.alveolar_l_min,
                                        "relative_venous_return": delivered.relative_venous_return,
                                        "clinical_validation": False}
    if explicit_airway:
        reading["respiratory_coordinates"] = gi_development_read("gi_respiratory_coordinates", state, anchors, profile)
    return reading


def with_drug_reading(reading, course, current):
    drugs = support.drug_course_reading(course, current)
    if drugs is not None:
        reading["airway_drug_effects"] = drugs
        reading["systemic_mental_status"] = reading["mental_status"]
        active = drugs["active"]
        if active["hypnosis"]:
            reading["mental_status"] = "Assessment obscured by observed hypnosis"
        elif active["motor_block"]:
            reading["mental_status"] = "Motor response unassessable; awareness unknown"
        elif drugs.get("pharmacological_assessment_unknown"):
            reading["mental_status"] = "Behavioral status not assessed under modeled pharmacology"
    return reading


def retired_clock(state):
    family = state["family_state"]
    return tuple((key, key in family, family.get(key)) for key in
                 ("perfusion_recovered_min", "mental_recovered", "anchored_level", "hemostasis_relief"))


class CoreHbMinutePort:
    def __init__(self, session, before, generation, submission):
        self.session = session
        self.before = before
        self.generation = generation
        self.submission = submission
        self.key = None
        self.course = None
        self.derived = None
        self.readings = []
        self.surface_readings = []
        self.congestion_witness = getattr(session.runner.adapter, "congestion_witness", None)
        self.assisted_delivery = getattr(session.runner.adapter, "assisted_delivery_declared", False)

    def _course(self, candidate, parsed, summaries, requested_until):
        if not self.assisted_delivery or support.ventilation_coordinates(candidate)["support"] not in ("NIV", "INVASIVE", "SPONTANEOUS"):
            support.require_spontaneous(candidate, session=self.session, summaries=summaries)
        minute = candidate["sim_time"]
        family = candidate["family_state"]
        # Do not infer treatment from the physiological state. Only executed
        # receipts (including releases), the measured oxygen setting and the
        # actual procedure time enter the existing mapping.
        key = (parsed, summaries, family.get("oxygen_fio2"), family.get("endoscopy_at"))
        if self.course is None or self.key != key or len(self.course.states) <= minute + 1:
            preview = deepcopy(self.session)
            if parsed is None:
                preview.observe_time(self.before, candidate, {"action_summaries": summaries})
            else:
                preview.observe(self.before, candidate, parsed,
                                {"executed": True, "action_summaries": summaries},
                                parsed["actions"], self.submission)
            _, _, known_derived, known_digest = collection._exact_minute(candidate, preview, self.generation, allow_unsettled=True)
            scenario = preview.runner.replay_input().to_dict()["scenario"]
            replay = preview.replay_primitive()
            # Reuse the same physiological solve while its *actual* input
            # prefix remains unchanged. No future orders are added. If a
            # longer horizon is unsupported, solve just the consumed minute.
            target = max(minute + 1, requested_until)
            try:
                course, _, _ = replay(scenario, target)
            except Exception:
                target = minute + 1
                course, _, _ = replay(scenario, target)
            if len(course.states) != target + 1 or course.states[minute].digest() != known_digest:
                raise collection.CollectionRefused("GI_HB_PREFIX_REPLAY_MISMATCH")
            derived = course.derived()
            if derived[minute].to_dict() != known_derived:
                raise collection.CollectionRefused("GI_CORE_RECOVERY_PREFIX_MISMATCH")
            self.key = deepcopy(key)
            self.course = course
            self.derived = derived
        return self.course

    def advance(self, candidate, parsed, summaries, requested_until):
        now = candidate["sim_time"]
        course = self._course(candidate, parsed, summaries, requested_until)
        before, after = course.states[now:now + 2]
        if self.assisted_delivery:
            active = getattr(after, "assisted_support", None) is not None
            family = candidate["family_state"]
            if active != bool(family.get("niv") or family.get("invasive")):
                raise collection.CollectionRefused("GI_ASSISTED_DELIVERED_BOUNDARY_MISMATCH")
        drugs = support.drug_course_reading(course, after)
        if self.assisted_delivery:
            support.reconcile_infusion_delivery(candidate, drugs)
        # Consecutive consumed minutes must themselves agree, even before
        # the full end-of-turn reconciliation.
        if self.readings and self.readings[-1]["end_digest"] != before.digest():
            raise collection.CollectionRefused("GI_HB_PREFIX_REWROTE_CONSUMED_MINUTE")
        if candidate["family_state"]["hemoglobin"] != before.hb:
            raise collection.CollectionRefused("GI_HB_STATE_CHANGED_AFTER_CORE_READ")
        clock = retired_clock(candidate)
        start_volume, end_volume = circulation_reading(before), circulation_reading(after)
        if candidate["family_state"]["circulation"] != start_volume["circulation"]:
            raise collection.CollectionRefused("GI_CORE_CIRCULATION_STATE_CHANGED")
        start_glucose, end_glucose = glucose_reading(before), glucose_reading(after)
        if candidate["family_state"]["glucose"] != start_glucose:
            raise collection.CollectionRefused("GI_CORE_GLUCOSE_STATE_CHANGED")
        organ_before = gi_development_read("gi_organ_reading", before, course.contributors) if self.assisted_delivery else None
        organ_after = gi_development_read("gi_organ_reading", after, course.contributors) if self.assisted_delivery else None
        if organ_after is not None:
            from laboratory_route import organ
            organ.advance(candidate, organ_before, organ_after)
        minute_hb.advance(candidate, start_hb=before.hb, end_hb=after.hb,
                          end_circulation=end_volume["circulation"], end_glucose=end_glucose,
                          **({"core_congestion": True} if self.congestion_witness is not None else {}),
                          core_assisted=bool(getattr(after, "assisted_support", None)),
                          explicit_airway_boundary=self.assisted_delivery,
                          core_renal=organ_after is not None and "renal" in organ_after)
        if candidate["family_state"]["glucose"] != end_glucose:
            raise collection.CollectionRefused("GI_CORE_GLUCOSE_STATE_CHANGED")
        if candidate["family_state"]["circulation"] != end_volume["circulation"]:
            raise collection.CollectionRefused("GI_CORE_CIRCULATION_STATE_CHANGED")
        if retired_clock(candidate) != clock:
            raise collection.CollectionRefused("GI_CORE_RETIRED_RECOVERY_CLOCK_CHANGED")
        if candidate["family_state"]["hemoglobin"] != after.hb:
            raise collection.CollectionRefused("GI_HB_STATE_CHANGED_AFTER_CORE_READ")
        self.readings.append({"start_minute": now, "end_minute": now + 1,
                              "start_digest": before.digest(), "end_digest": after.digest(),
                              "start_hb": before.hb, "end_hb": after.hb,
                              "source": "COMMON_CORE_DEVELOPMENT",
                              "legacy_hb_calculated": False, "legacy_recovery_clock_calculated": False,
                              "legacy_circulation_calculated": False,
                              "start_volume": start_volume, "end_volume": end_volume,
                              "start_glucose": start_glucose, "end_glucose": end_glucose,
                              "legacy_glucose_calculated": False,
                              **({"start_organ": organ_before, "end_organ": organ_after} if organ_after is not None else {})})

    def publish_surface(self, candidate, parsed, summaries, requested_until):
        now = candidate["sim_time"]
        # After a minute, publish the very boundary already consumed by the
        # minute port. Zero-minute actions still require an exact snapshot.
        if not self.readings or self.readings[-1]["end_minute"] != now:
            self._course(candidate, parsed, summaries, requested_until)
        current = self.course.states[now]
        reading = display_reading(self.derived[now].to_dict(), current,
                                  self.session.runner.anchors, self.session.runner.profile,
                                  self.congestion_witness, explicit_airway=self.assisted_delivery)
        with_drug_reading(reading, self.course, current)
        if self.assisted_delivery:
            extra = gi_development_read("gi_organ_reading", current, self.course.contributors)
            if extra is not None:
                reading["organ_models"] = extra
        support.require_supported_overload(candidate, reading["overload_coordinates"])
        volume = circulation_reading(current)
        if candidate["family_state"]["circulation"] != volume["circulation"]:
            raise collection.CollectionRefused("GI_CORE_CIRCULATION_STATE_CHANGED")
        if candidate["family_state"]["glucose"] != glucose_reading(current):
            raise collection.CollectionRefused("GI_CORE_GLUCOSE_STATE_CHANGED")
        digest = current.digest()
        clock = retired_clock(candidate)
        surface.surface(candidate, reading)
        if self.congestion_witness is not None:
            candidate["family_state"]["common_core_congestion"] = deepcopy(reading["overload_coordinates"])
        if retired_clock(candidate) != clock:
            raise collection.CollectionRefused("GI_CORE_RETIRED_RECOVERY_CLOCK_CHANGED")
        surface.reconcile_explicit_surface(candidate, reading)
        expected = {k: reading[v] for k, v in surface.OBSERVABLE_FIELDS.items()}
        if any(candidate["observable"].get(k) != v for k, v in expected.items()):
            raise collection.CollectionRefused("GI_CORE_SURFACE_CHANGED")
        if (candidate["hidden"].get("core_oxygen_delivery_relative_to_arrival") != reading["delivery_rel"]
                or candidate["hidden"].get("core_output_relative_to_arrival") != reading["output_rel"]
                or "oxygen_delivery" in candidate["hidden"] or "tissue_perfusion" in candidate["hidden"]):
            raise collection.CollectionRefused("GI_CORE_DELIVERY_PROXY_NOT_RETIRED")
        if ("pulmonary_congestion" in candidate["hidden"]
                or candidate["hidden"].get("core_lung_water_coordinate") != current.L
                or candidate["hidden"].get("core_gas_exchange_impairment") != current.G):
            raise collection.CollectionRefused("GI_CORE_CONGESTION_PROXY_NOT_RETIRED")
        self.surface_readings.append({"minute": now, "state_digest": digest,
                                      "fields": reading, "source": "COMMON_CORE_DEVELOPMENT"})

    def reconcile(self, final_course, end_minute, state):
        if self.surface_readings:
            derived_surface = final_course.derived()
            for receipt in self.surface_readings:
                minute = receipt["minute"]
                final_state = final_course.states[minute]
                expected = display_reading(derived_surface[minute].to_dict(), final_state,
                                           self.session.runner.anchors, self.session.runner.profile,
                                           self.congestion_witness, explicit_airway=self.assisted_delivery)
                with_drug_reading(expected, final_course, final_state)
                if self.assisted_delivery:
                    extra = gi_development_read("gi_organ_reading", final_state, final_course.contributors)
                    if extra is not None:
                        expected["organ_models"] = extra
                if (final_state.digest() != receipt["state_digest"] or expected != receipt["fields"]):
                    raise collection.CollectionRefused("GI_CORE_SURFACE_DISAGREES_WITH_REPLAY")
            final = self.surface_readings[-1]["fields"]
            surface.reconcile_explicit_surface(state, final)
            if self.assisted_delivery:
                support.reconcile_infusion_delivery(state, final.get("airway_drug_effects"))
            if any(state["observable"].get(k) != final[v] for k, v in surface.OBSERVABLE_FIELDS.items()):
                raise collection.CollectionRefused("GI_CORE_SURFACE_CHANGED")
            if (state["hidden"].get("core_oxygen_delivery_relative_to_arrival") != final["delivery_rel"]
                    or state["hidden"].get("core_output_relative_to_arrival") != final["output_rel"]
                    or "oxygen_delivery" in state["hidden"]):
                raise collection.CollectionRefused("GI_CORE_DELIVERY_PROXY_NOT_RETIRED")
        if not self.readings:
            return
        if (self.readings[0]["start_minute"] != self.before["sim_time"]
                or self.readings[-1]["end_minute"] != end_minute):
            raise collection.CollectionRefused("GI_HB_MINUTE_COVERAGE_MISMATCH")
        for reading in self.readings:
            for side in ("start", "end"):
                actual = final_course.states[reading[side + "_minute"]]
                if side + "_organ" in reading:
                    if gi_development_read("gi_organ_reading", actual, final_course.contributors) != reading[side + "_organ"]:
                        raise collection.CollectionRefused("GI_CORE_ORGAN_MINUTE_DISAGREES_WITH_REPLAY")
                if (actual.digest() != reading[side + "_digest"]
                        or actual.hb != reading[side + "_hb"]
                        or circulation_reading(actual) != reading[side + "_volume"]
                        or glucose_reading(actual) != reading[side + "_glucose"]):
                    raise collection.CollectionRefused("GI_HB_MINUTE_DISAGREES_WITH_SETTLED_REPLAY")
        if state["family_state"]["glucose"] != self.readings[-1]["end_glucose"]:
            raise collection.CollectionRefused("GI_CORE_GLUCOSE_STATE_CHANGED")
        if state["family_state"]["circulation"] != self.readings[-1]["end_volume"]["circulation"]:
            raise collection.CollectionRefused("GI_CORE_CIRCULATION_STATE_CHANGED")
        if state["family_state"]["hemoglobin"] != self.readings[-1]["end_hb"]:
            raise collection.CollectionRefused("GI_HB_STATE_CHANGED_AFTER_CORE_READ")
