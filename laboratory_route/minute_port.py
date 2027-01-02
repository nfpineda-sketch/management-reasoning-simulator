"""Read exact minute boundaries through the existing common-core replay.

A cached prefix holds only the receipts actually accepted so far. It is
invalidated on any receipt or mapped source/oxygen change. Numerical states
beyond the next minute are private optimization, never published. Each
consumed state must match the final settled episode before commit.
"""
from copy import deepcopy

import math

from family_engine import MENTAL_RECOVERY, _perfusion_is_recovered
from laboratory_route import collection, minute_hb, surface


def recovery_reading(derived):
    """Keep the authored recovery predicate, but give it core inputs only."""
    fields = {key: derived.get(key) for key in ("sbp", "spo2", "crt_s")}
    if type(derived.get("pulse_present")) is not bool:
        raise collection.CollectionRefused("GI_CORE_RECOVERY_PULSE_UNAVAILABLE")
    if derived["pulse_present"] and any(
            isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
            for value in fields.values()):
        raise collection.CollectionRefused("GI_CORE_RECOVERY_INPUT_UNAVAILABLE")
    # The no-pulse state cannot meet the inherited perfusion predicate.
    recovered = derived["pulse_present"] and _perfusion_is_recovered({
        "observable": {"sbp": fields["sbp"], "spo2": fields["spo2"], "crt": fields["crt_s"]}})
    return {**fields, "pulse_present": derived["pulse_present"], "recovered": recovered,
            "source": "COMMON_CORE_DEVELOPMENT"}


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

    def _course(self, candidate, parsed, summaries, requested_until):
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
        # Consecutive consumed minutes must themselves agree, even before
        # the full end-of-turn reconciliation.
        if self.readings and self.readings[-1]["end_digest"] != before.digest():
            raise collection.CollectionRefused("GI_HB_PREFIX_REWROTE_CONSUMED_MINUTE")
        if candidate["family_state"]["hemoglobin"] != before.hb:
            raise collection.CollectionRefused("GI_HB_STATE_CHANGED_AFTER_CORE_READ")
        recovery = recovery_reading(self.derived[now].to_dict())
        f = candidate["family_state"]
        previous_count = f.get("perfusion_recovered_min", 0)
        previous_latch = bool(f.get("mental_recovered", False))
        expected_count = max(0, previous_count + (1 if recovery["recovered"] else -1))
        expected_latch = previous_latch or expected_count >= MENTAL_RECOVERY["delay_min"]
        minute_hb.advance(candidate, start_hb=before.hb, end_hb=after.hb,
                          start_recovered=recovery["recovered"])
        if candidate["family_state"]["hemoglobin"] != after.hb:
            raise collection.CollectionRefused("GI_HB_STATE_CHANGED_AFTER_CORE_READ")
        if (f["perfusion_recovered_min"] != expected_count
                or bool(f.get("mental_recovered", False)) != expected_latch):
            raise collection.CollectionRefused("GI_CORE_RECOVERY_CLOCK_CHANGED")
        recovery.update(start_count=previous_count, end_count=expected_count,
                        start_latch=previous_latch, end_latch=expected_latch)
        self.readings.append({"start_minute": now, "end_minute": now + 1,
                              "start_digest": before.digest(), "end_digest": after.digest(),
                              "start_hb": before.hb, "end_hb": after.hb,
                              "source": "COMMON_CORE_DEVELOPMENT",
                              "legacy_hb_calculated": False, "recovery_input": recovery})

    def publish_surface(self, candidate, parsed, summaries, requested_until):
        now = candidate["sim_time"]
        # After a minute, publish the very boundary already consumed by the
        # minute port. Zero-minute actions still require an exact snapshot.
        if not self.readings or self.readings[-1]["end_minute"] != now:
            self._course(candidate, parsed, summaries, requested_until)
        reading = surface.core_readings(self.derived[now].to_dict())
        digest = self.course.states[now].digest()
        surface.surface(candidate, reading)
        expected = {"sbp": reading["sbp"], "dbp": reading["dbp"],
                    "map": reading["map"], "crt": reading["crt_s"]}
        if any(candidate["observable"].get(k) != v for k, v in expected.items()):
            raise collection.CollectionRefused("GI_CORE_SURFACE_CHANGED")
        self.surface_readings.append({"minute": now, "state_digest": digest,
                                      "fields": reading, "source": "COMMON_CORE_DEVELOPMENT"})

    def reconcile(self, final_course, end_minute, state):
        if self.surface_readings:
            derived_surface = final_course.derived()
            for receipt in self.surface_readings:
                minute = receipt["minute"]
                if (final_course.states[minute].digest() != receipt["state_digest"]
                        or surface.core_readings(derived_surface[minute].to_dict()) != receipt["fields"]):
                    raise collection.CollectionRefused("GI_CORE_SURFACE_DISAGREES_WITH_REPLAY")
            final = self.surface_readings[-1]["fields"]
            if any(state["observable"].get(k) != final[v] for k, v in
                   (("sbp", "sbp"), ("dbp", "dbp"), ("map", "map"), ("crt", "crt_s"))):
                raise collection.CollectionRefused("GI_CORE_SURFACE_CHANGED")
        if not self.readings:
            return
        if (self.readings[0]["start_minute"] != self.before["sim_time"]
                or self.readings[-1]["end_minute"] != end_minute):
            raise collection.CollectionRefused("GI_HB_MINUTE_COVERAGE_MISMATCH")
        derived = final_course.derived()
        for reading in self.readings:
            expected_recovery = recovery_reading(derived[reading["start_minute"]].to_dict())
            if any(reading["recovery_input"].get(k) != value for k, value in expected_recovery.items()):
                raise collection.CollectionRefused("GI_CORE_RECOVERY_DISAGREES_WITH_SETTLED_REPLAY")
            for side in ("start", "end"):
                actual = final_course.states[reading[side + "_minute"]]
                if (actual.digest() != reading[side + "_digest"]
                        or actual.hb != reading[side + "_hb"]):
                    raise collection.CollectionRefused("GI_HB_MINUTE_DISAGREES_WITH_SETTLED_REPLAY")
        clock = self.readings[-1]["recovery_input"]
        if (state["family_state"].get("perfusion_recovered_min") != clock["end_count"]
                or bool(state["family_state"].get("mental_recovered", False)) != clock["end_latch"]):
            raise collection.CollectionRefused("GI_CORE_RECOVERY_CLOCK_CHANGED")
        if state["family_state"]["hemoglobin"] != self.readings[-1]["end_hb"]:
            raise collection.CollectionRefused("GI_HB_STATE_CHANGED_AFTER_CORE_READ")
