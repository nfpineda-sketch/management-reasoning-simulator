"""Stage 3B · E2 and E3 (FD-MANDATE-02 to FD-MANDATE-04): the COMPLETE multivariable trajectory of a development
encounter, and the coherence invariants over it.

WHY HERE AND NOT IN ``clinical_core/``. The Phase 3 layer never edits the common core: the digest of the live core
covers all of its sources and the reconstruction of the Phase 2 closure depends on it. This module therefore adds
no physiology; it READS what is already computed and certified, and it checks that the result is coherent.

WHERE EVERY VALUE COMES FROM. Nothing here is a second simulator and nothing is a new parameter:

* the common core's own derived observables for EVERY minute (``ShadowSession.minutes``: pressure, heart rate,
  respiratory rate, SpO2, capillary refill, lactate, rhythm, the relative output and delivery);
* the common core's state channels for every minute (V, T, P, D, N, haemoglobin, the blood ledger and each disease
  module's own record), read through the layer's ONE replay primitive, never by calling ``integration.run`` here;
* the shared neurologic reading the live development authority ALREADY records minute by minute (Amendment 2, run
  beside the encounter as a comparison candidate, never authoritative and never visible to a resident), which the
  CALLER reads where it was recorded and hands in: this module opens no authority record of its own;
* what the legacy engine actually SHOWED at each decision point (the Phase 0 observation snapshot of the turn).

THE THREE CLASSES (FD-MANDATE-02, the generalization principle). Every variable declares which kind of mechanism
computes it, so that a reader can tell a shared physiological mechanism from a disease rule and from a property of
this patient:

* ``COMMON_MECHANISM`` -- the shared physiology: pressure from volume, tone and pump; heart rate from the
  sympathetic composition; capillary refill from the output deficit; lactate from the oxygen debt; consciousness
  from the neurologic state. These carry to any family.
* ``DISEASE_MECHANISM`` -- what the disease module contributes (for an upper GI bleed: the source and its rate,
  the share left by acid suppression, the share left after haemostasis).
* ``CASE_PROPERTY`` -- what this patient brings (the arrival anchors, the chart).

E3, THE INVARIANTS. They protect CAUSAL relations, not one clinical presentation (FD-MANDATE-03 of the stage
brief): a compensated patient may hold a normal pressure with a poor perfusion, and a hypotensive patient need not
be obtunded. So no check reads a pressure threshold, and every check that compares two minutes allows a response to
be delayed. A finding is classified, never silently fatal:

* ``MECHANISM_VIOLATION`` -- the physiology contradicted itself; it must be fixed.
* ``CROSS_ENGINE_DIVERGENCE`` -- the two engines disagree about a variable neither of them owns alone. Today that
  is the expected state of the hybrid room, and it is the measurement the faculty package is built on.
* ``DECLARED_LIMITATION`` -- known, declared, not a defect of this run.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Mapping, Sequence

LAYER_VERSION = "3B-E2-1"

#: The three kinds of mechanism a value can come from (FD-MANDATE-02).
COMMON, DISEASE, CASE = "COMMON_MECHANISM", "DISEASE_MECHANISM", "CASE_PROPERTY"
#: How a finding is classified. Only the first is a defect of the physiology.
VIOLATION, DIVERGENCE, LIMITATION = "MECHANISM_VIOLATION", "CROSS_ENGINE_DIVERGENCE", "DECLARED_LIMITATION"
#: Floating point noise. A change smaller than this is not a change.
EPS = 1e-9


@dataclass(frozen=True)
class Variable:
    """One variable of the bedside presentation: where each engine puts it, and which kind of mechanism makes it."""

    key: str
    label: str
    units: str
    core: str                      # the key in the core's derived dict, or "state:<attribute>"
    legacy: str | None             # the key in the engine's observable, or None when the engine does not show it
    mechanism: str
    how: str                       # the mechanism, in one line


#: The presentation the faculty judges as a whole (FD-MANDATE-02: the patient, not a variable at a time).
VARIABLES = (
    Variable("sbp", "Systolic pressure", "mmHg", "sbp", "sbp", COMMON,
             "arterial pressure from the pump's output and the vascular tone"),
    Variable("dbp", "Diastolic pressure", "mmHg", "dbp", "dbp", COMMON,
             "arterial pressure from the pump's output and the vascular tone"),
    Variable("map", "Mean arterial pressure", "mmHg", "map", "map", COMMON,
             "derived from the systolic and the diastolic"),
    Variable("hr", "Heart rate", "/min", "monitor_rate_bpm", "hr", COMMON,
             "the rhythm's rate with the sympathetic composition (debt, acute deficit, hypoxaemia, baroreflex, distress)"),
    Variable("respiratory_rate", "Respiratory rate", "/min", "respiratory_rate", "respiratory_rate", COMMON,
             "the composed respiratory drive (intrinsic, acid, hypoxaemic) times the central availability"),
    Variable("spo2", "Oxygen saturation", "%", "spo2", "spo2", COMMON,
             "gas exchange from the lung water, with the inspired fraction"),
    Variable("crt_s", "Capillary refill", "s", "crt_s", "crt", COMMON,
             "the arrival refill plus the output deficit: a perfusion mechanism, never a pressure threshold"),
    Variable("lactate", "Lactate", "mmol/L", "lactate", None, COMMON,
             "the oxygen debt and its clearance"),
    Variable("hb", "Haemoglobin", "g/dL", "state:hb", None, COMMON,
             "the red cells left in the circulating volume, with dilution and transfusion"),
    Variable("consciousness", "Consciousness", "category", "consciousness_level", "mental_status", COMMON,
             "today a ladder read from the pressure and the saturation; the Amendment 2 overlay derives it from the neurologic state"),
    Variable("pulse_present", "Pulse", "present", "pulse_present", "pulse_present", COMMON, "the rhythm's output"),
    Variable("rhythm", "Rhythm", "label", "rhythm", "rhythm", COMMON, "the rhythm state machine"),
)
VARIABLE_KEYS = tuple(variable.key for variable in VARIABLES)
BY_KEY = {variable.key: variable for variable in VARIABLES}

#: The mechanism quantities a reader needs to SEE WHY a variable moved. Not shown to a resident.
MECHANISM_KEYS = ("output_rel", "delivery_rel", "pressure_rel")
#: The core's state channels kept per minute: the shared physiological state (COMMON) behind the presentation.
CHANNELS = ("V", "T", "P", "D", "N", "G", "L", "W", "hb", "glucose", "k")
#: The blood ledger of the shared haemorrhage state (COMMON: any family that bleeds or is given fluid uses it).
BLOOD_FIELDS = ("shed_ml", "crystalloid_in_ml", "crystalloid_out_ml", "transfused_ml", "transfused_red_cells", "refill_ml")
#: The auxiliary drives the composition reads (COMMON).
AUX_FIELDS = ("lactate_excess_mmol_l", "sympathetic_drive", "oxygen_demand", "collapse_burden", "metabolic_acid_burden")
#: What a disease module records about itself. Read generically: whatever modules the core ran (DISEASE).
DISEASE_PREFIX = "disease_module:"
#: Rhythms that perfuse: with one of these a missing pulse is nothing the rhythm produced. A rhythm that is absent
#: from the record is missing DATA, and this check says nothing about it.
PERFUSING_RHYTHMS = frozenset({"sinus", "sinus tachycardia", "sinus bradycardia", "atrial fibrillation", "supraventricular tachycardia"})


# -- E2: reading the trajectory -------------------------------------------------------------------------------

def plain(value: Any) -> Any:
    """A plain, writable copy: the core's own records are frozen mappings, which no record file can hold."""
    if isinstance(value, Mapping):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    return value


def core_states(runner: Any, replay: Callable) -> dict:
    """Every minute's core STATE, by minute, through the ONE replay primitive, which the CALLER hands in.

    The runner keeps only each minute's digest and its derived observables, so the channels (the haemoglobin among
    them) are read by replaying the run's own captured input. This module never reaches the runtime layer itself:
    the single primitive that is allowed to replay a captured input is passed to it, so nothing here imports the
    layer, reads an authority artifact or calls ``integration.run``.
    """
    captured = None if runner is None else runner.replay_input()
    if captured is None or replay is None:
        return {}
    trajectory, _anchors, _profile = replay(captured.to_dict()["scenario"])
    out = {}
    for index, state in enumerate(trajectory.states):
        row = {name: _number(getattr(state, name, None)) for name in CHANNELS}
        blood, aux = getattr(state, "blood", None), getattr(state, "aux", None)
        row["blood"] = {name: _number(getattr(blood, name, None)) for name in BLOOD_FIELDS}
        row["aux"] = {name: _number(getattr(aux, name, None)) for name in AUX_FIELDS}
        row["disease"] = {name[len(DISEASE_PREFIX):]: plain(record)
                          for name, record in dict(getattr(state, "internal", {}) or {}).items()
                          if str(name).startswith(DISEASE_PREFIX)}
        out[index] = row
    return out


def core_series(shadow: Any, replay: Callable) -> dict:
    """Every minute the common core computed for this encounter: its derived observables and its state."""
    minutes, states = {}, core_states(getattr(shadow, "runner", None), replay)
    for item in getattr(shadow, "minutes", ()) or ():
        derived = dict(item.derived or {})
        minutes[int(item.minute)] = {
            "minute": int(item.minute),
            "observables": {key: derived.get(BY_KEY[key].core) for key in VARIABLE_KEYS
                            if not BY_KEY[key].core.startswith("state:")},
            "mechanism": {name: _number(derived.get(name)) for name in MECHANISM_KEYS},
            "state": states.get(int(item.minute), {}),
            "compared_with_the_engine": bool(getattr(item, "compared_against_legacy", False)),
        }
    for minute, row in minutes.items():                                  # the channels the engine never shows
        state = row["state"]
        for key in VARIABLE_KEYS:
            source = BY_KEY[key].core
            if source.startswith("state:"):
                row["observables"][key] = state.get(source.split(":", 1)[1]) if state else None
    return minutes


def overlay_series(rows: Sequence[Mapping] | None) -> dict:
    """The shared neurologic reading the authority already recorded, by minute, as the CALLER hands it in.

    It is the Amendment 2 mechanism (the neurologic state F, the collapse burden and the relative delivery) that ran
    beside the encounter as a COMPARISON. It never wrote a mental status and never reached a resident. This module
    does not go and get it: the caller reads it where it was recorded and passes the rows, so nothing here opens an
    authority record.
    """
    out = {}
    for row in rows or ():
        if row.get("minute") is None:
            continue
        out[int(row["minute"])] = plain(row)
    return out


def legacy_points(entries: Sequence[Mapping]) -> dict:
    """What the LEGACY engine showed at each decision point, by minute.

    The engine is observed only where the encounter observed it -- at the end of a turn -- while the core has every
    minute. That asymmetry is a property of the two engines, not a gap in this reading, and it is declared.
    """
    points = {}
    for entry in entries or ():
        snapshot = dict(entry.get("observation_snapshot") or {})
        visible = dict(snapshot.get("visible") or {})
        minute = int(snapshot.get("minute", entry.get("response_time_min", 0)) or 0)
        points[minute] = {"minute": minute,
                          "visible": {key: visible.get(BY_KEY[key].legacy) for key in VARIABLE_KEYS
                                      if BY_KEY[key].legacy is not None},
                          "inconsistencies": list(snapshot.get("inconsistencies") or ())}
    return points


def interventions(entries: Sequence[Mapping]) -> tuple:
    """Every order that was carried out, with the minute it acted and what it was. Read from the order ledger."""
    out = []
    for entry in entries or ():
        for order in entry.get("orders") or ():
            if str(order.get("fate") or "") != "EXECUTED":
                continue
            out.append({"minute": int(entry.get("decision_time_min", 0) or 0),
                        "until_minute": int(entry.get("response_time_min", 0) or 0),
                        "class": str(order.get("class") or ""), "order": str(order.get("canonical") or order.get("span") or ""),
                        "order_id": order.get("order_id")})
    return tuple(out)


def trajectory(*, case_id: str, path_id: str, shadow: Any, overlay_rows: Sequence[Mapping] | None,
               entries: Sequence[Mapping], replay: Callable, given: Sequence[Mapping] = ()) -> dict:
    """One encounter as ONE clinical picture: every variable, every minute, with its interventions and both engines."""
    core = core_series(shadow, replay)
    overlay = overlay_series(overlay_rows)
    legacy = legacy_points(entries)
    acts = interventions(entries)
    minutes = sorted(core)
    return {
        "layer_version": LAYER_VERSION, "case_id": case_id, "path_id": path_id,
        "variables": [dict(key=v.key, label=v.label, units=v.units, mechanism=v.mechanism, how=v.how,
                           core=v.core, legacy=v.legacy) for v in VARIABLES],
        "minutes": [dict(core[minute], overlay=overlay.get(minute), legacy=legacy.get(minute)) for minute in minutes],
        "interventions": list(acts),
        "steps_given": [dict(step) for step in given or ()],
        "decision_points": sorted(legacy),
        "horizon_min": minutes[-1] if minutes else 0,
    }


# -- E3: the coherence invariants ------------------------------------------------------------------------------

@dataclass(frozen=True)
class Finding:
    check: str
    kind: str
    minute: int | None
    detail: str

    def to_dict(self) -> dict:
        return {"check": self.check, "kind": self.kind, "minute": self.minute, "detail": self.detail}


@dataclass(frozen=True)
class Check:
    """One invariant: what it protects, and why it is not a clinical presentation in disguise."""

    name: str
    protects: str
    run: Callable
    mechanism: str = COMMON


def _number(value: Any) -> Any:
    return float(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else value


def _rows(trajectory: Mapping) -> list:
    return list(trajectory.get("minutes") or ())


def _obs(row: Mapping, key: str) -> Any:
    return (row.get("observables") or {}).get(key)


def _blood(row: Mapping, field_name: str) -> float | None:
    return ((row.get("state") or {}).get("blood") or {}).get(field_name)


def _acted_from(trajectory: Mapping, classes: Sequence[str]) -> int | None:
    """The first minute at which an order of one of these classes was carried out, or None."""
    minutes = [int(act["minute"]) for act in trajectory.get("interventions") or () if act.get("class") in classes]
    return min(minutes) if minutes else None


def _pairs(rows: Sequence[Mapping]):
    return zip(rows, rows[1:])


def check_no_effect_before_its_cause(trajectory: Mapping) -> list:
    """Nothing a treatment does appears before the treatment acted. A delayed effect is allowed; a retroactive one is not."""
    found, rows = [], _rows(trajectory)
    for classes, field_name, what in ((("fluid",), "crystalloid_in_ml", "crystalloid"),
                                      (("blood",), "transfused_red_cells", "transfused red cells")):
        first = _acted_from(trajectory, classes)
        for row in rows:
            value = _blood(row, field_name)
            if value and value > EPS and (first is None or int(row["minute"]) < first):
                found.append(Finding("no_effect_before_its_cause", VIOLATION, int(row["minute"]),
                                     f"{what} is in the blood ledger at minute {row['minute']} "
                                     f"{'before any such order ran' if first is None else f'before the order ran at minute {first}'}"))
                break
    return found


def check_loss_is_not_undone(trajectory: Mapping) -> list:
    """Blood already shed is never unshed, and fluid already given is never ungiven. The ledger only grows."""
    found = []
    for field_name in ("shed_ml", "crystalloid_in_ml", "transfused_ml"):
        for before, after in _pairs(_rows(trajectory)):
            first, second = _blood(before, field_name), _blood(after, field_name)
            if first is not None and second is not None and second < first - EPS:
                found.append(Finding("loss_is_not_undone", VIOLATION, int(after["minute"]),
                                     f"{field_name} fell from {first:.1f} to {second:.1f} between minutes "
                                     f"{before['minute']} and {after['minute']}"))
                break
    return found


def check_debt_follows_delivery(trajectory: Mapping) -> list:
    """The oxygen debt grows only while delivery is under demand and falls only while it is over it.

    This is the causal link the presentation rests on. It reads no pressure: a compensated patient whose delivery is
    met does not accumulate debt whatever the pressure reads, and a patient whose delivery is short accumulates it
    even while the pressure looks acceptable.
    """
    found = []
    for before, after in _pairs(_rows(trajectory)):
        delivery = (before.get("mechanism") or {}).get("delivery_rel")
        demand = ((before.get("state") or {}).get("aux") or {}).get("oxygen_demand")
        first, second = (before.get("state") or {}).get("D"), (after.get("state") or {}).get("D")
        if None in (delivery, demand, first, second):
            continue
        change = second - first
        if change > EPS and delivery > demand + EPS:
            found.append(Finding("debt_follows_delivery", VIOLATION, int(after["minute"]),
                                 f"the oxygen debt grew ({first:.3f} to {second:.3f}) while delivery {delivery:.3f} was above demand {demand:.3f}"))
        elif change < -EPS and delivery < demand - EPS:
            found.append(Finding("debt_follows_delivery", VIOLATION, int(after["minute"]),
                                 f"the oxygen debt fell ({first:.3f} to {second:.3f}) while delivery {delivery:.3f} was below demand {demand:.3f}"))
    return found[:1]


def check_perfusion_follows_output_not_pressure(trajectory: Mapping) -> list:
    """Capillary refill answers the output deficit, never a pressure threshold.

    So a normal pressure does not buy a normal refill, and the refill does not improve while the output falls.
    """
    found = []
    for before, after in _pairs(_rows(trajectory)):
        first, second = _obs(before, "crt_s"), _obs(after, "crt_s")
        output_before = (before.get("mechanism") or {}).get("output_rel")
        output_after = (after.get("mechanism") or {}).get("output_rel")
        if None in (first, second, output_before, output_after):
            continue
        if second < first - EPS and output_after < output_before - EPS:
            found.append(Finding("perfusion_follows_output_not_pressure", VIOLATION, int(after["minute"]),
                                 f"the refill improved ({first:.2f}s to {second:.2f}s) while the relative output fell "
                                 f"({output_before:.3f} to {output_after:.3f})"))
    return found[:1]


def check_haemoglobin_follows_red_cells_and_volume(trajectory: Mapping) -> list:
    """Haemoglobin is a concentration: it rises only when red cells are added or the volume holding them contracts.

    Both are real. Transfusion adds red cells; continuing haemorrhage takes whole blood away and concentrates what
    is left, until plasma refill and crystalloid dilute it again. What would be wrong is a rise with neither.
    """
    found = []
    for before, after in _pairs(_rows(trajectory)):
        first, second = _obs(before, "hb"), _obs(after, "hb")
        cells_before, cells_after = _blood(before, "transfused_red_cells"), _blood(after, "transfused_red_cells")
        volume_before, volume_after = (before.get("state") or {}).get("V"), (after.get("state") or {}).get("V")
        if None in (first, second, cells_before, cells_after, volume_before, volume_after):
            continue
        if second > first + 1e-6 and cells_after <= cells_before + EPS and volume_after >= volume_before - EPS:
            found.append(Finding("haemoglobin_follows_red_cells_and_volume", VIOLATION, int(after["minute"]),
                                 f"haemoglobin rose from {first:.3f} to {second:.3f} g/dL with no red cells added "
                                 f"and no fall in the volume ({volume_before:.1f} to {volume_after:.1f})"))
    return found[:1]


def check_consciousness_follows_a_mechanism(trajectory: Mapping) -> list:
    """Consciousness answers a mechanism, not a reading.

    The check is deliberately weak on the clinical side: it does NOT require a hypotensive patient to be obtunded,
    and it does not forbid an alert patient at a low pressure. It requires only that the level move when and only
    when its own driver moved. Under today's default the driver IS a pressure and saturation ladder, so a finding
    here is reported as a divergence from the shared mechanism, which is the faculty question of the stage, and not
    as a defect of this run.
    """
    found, rows = [], _rows(trajectory)
    for before, after in _pairs(rows):
        first, second = _obs(before, "consciousness"), _obs(after, "consciousness")
        overlay_before, overlay_after = before.get("overlay") or {}, after.get("overlay") or {}
        if None in (first, second) or not overlay_before or not overlay_after:
            continue
        driver_before, driver_after = overlay_before.get("F"), overlay_after.get("F")
        if driver_before is None or driver_after is None:
            continue
        if second != first and abs(float(driver_after) - float(driver_before)) <= EPS:
            found.append(Finding("consciousness_follows_a_mechanism", DIVERGENCE, int(after["minute"]),
                                 f"the shown level changed ({first} to {second}) while the shared neurologic state F did not "
                                 f"({driver_before}): under the default profile the level is a pressure and saturation ladder"))
    return found[:1]


def check_one_source_for_each_variable(trajectory: Mapping) -> list:
    """Every variable the resident sees has ONE engine of record, and the authority's own fields agree with it.

    Where the common core has authority the two must be the same number. Where it has none they may differ, and the
    size of that difference is the measurement this stage is built on, never a silent fix.
    """
    found = []
    for row in _rows(trajectory):
        legacy = (row.get("legacy") or {}).get("visible")
        if not legacy:
            continue
        for key in ("sbp", "dbp", "map"):                                # the authority's own domain: the two it writes and the mean it derives
            core_value, shown = _obs(row, key), legacy.get(key)
            if core_value is None or shown is None:
                continue
            if abs(round(float(core_value)) - float(shown)) > 1.0:
                found.append(Finding("one_source_for_each_variable", VIOLATION, int(row["minute"]),
                                     f"{key}: the core says {float(core_value):.1f} and the room shows {shown} at a minute the authority owns"))
    return found[:1]


def check_cross_engine_divergence(trajectory: Mapping) -> list:
    """How far apart the two engines are on every variable NEITHER owns alone. A measurement, not a defect.

    One finding per variable, with how many decision points disagreed and the widest gap: a per-minute list would
    bury the measurement under its own length.
    """
    gaps: dict = {}
    for row in _rows(trajectory):
        legacy = (row.get("legacy") or {}).get("visible")
        if not legacy:
            continue
        for key in ("hr", "respiratory_rate", "spo2", "crt_s", "consciousness"):
            core_value, shown = _obs(row, key), legacy.get(key)
            if core_value is None or shown is None:
                continue
            if key == "consciousness":
                overlay = (row.get("overlay") or {}).get("mental_status")
                if overlay is not None and str(overlay) != str(shown):
                    entry = gaps.setdefault(key, {"points": 0, "worst": 0.0, "minute": None, "detail": ""})
                    entry["points"] += 1
                    entry["minute"] = entry["minute"] if entry["minute"] is not None else int(row["minute"])
                    entry["detail"] = f"the shared mechanism says {overlay!r} and the room shows {shown!r}"
                continue
            try:
                gap = abs(float(core_value) - float(shown))
            except (TypeError, ValueError):
                continue
            if gap > 0.5:
                entry = gaps.setdefault(key, {"points": 0, "worst": 0.0, "minute": None, "detail": ""})
                entry["points"] += 1
                if gap > entry["worst"]:
                    entry["worst"], entry["minute"] = gap, int(row["minute"])
                    entry["detail"] = f"the core says {float(core_value):.1f} and the room shows {shown}"
    return [Finding("cross_engine_divergence", DIVERGENCE, entry["minute"],
                    f"{key}: {entry['detail']} ({entry['points']} decision point(s)"
                    + (f", widest gap {entry['worst']:.1f}" if entry["worst"] else "") + ")")
            for key, entry in sorted(gaps.items())]


def check_common_variables_respond(trajectory: Mapping) -> list:
    """Which shared variables never moved across the whole encounter.

    A variable that holds exactly one value for two hours, while the patient bled and was treated, is not a
    physiological contradiction: it is a mechanism the live profile leaves switched off. It is reported as a
    DECLARED LIMITATION so that a reader sees it, and it is the stage's own question for the faculty.
    """
    found, rows = [], _rows(trajectory)
    if len(rows) < 2:
        return found
    for key in ("hr", "respiratory_rate", "spo2", "lactate", "crt_s"):
        values = [_obs(row, key) for row in rows]
        numbers = [float(value) for value in values if isinstance(value, (int, float)) and not isinstance(value, bool)]
        if len(numbers) < 2:
            continue
        if max(numbers) - min(numbers) <= 1e-6:
            found.append(Finding("common_variables_respond", LIMITATION, None,
                                 f"{key}: the core held {numbers[0]:.2f} for every one of the {len(numbers)} minutes; "
                                 "the shared mechanism is inert under the live GI profile"))
    return found


def check_no_arrest_is_invented(trajectory: Mapping) -> list:
    """A pulse is lost only where the core's own rhythm lost it. Nothing here declares a terminal state."""
    found = []
    for row in _rows(trajectory):
        pulse, rhythm = _obs(row, "pulse_present"), _obs(row, "rhythm")
        # A rhythm that is MISSING is missing data, never a perfusing rhythm: the check says nothing about it.
        if pulse is False and isinstance(rhythm, str) and rhythm.strip().lower() in PERFUSING_RHYTHMS:
            found.append(Finding("no_arrest_is_invented", VIOLATION, int(row["minute"]),
                                 f"the pulse is absent while the rhythm is {rhythm!r}"))
    return found[:1]


def check_source_control_is_recorded(trajectory: Mapping) -> list:
    """The disease module's own record moves only in one direction: a controlled source is not uncontrolled again.

    DISEASE mechanism. Rebleeding is NOT represented today, so a source that becomes uncontrolled again would be a
    mechanism nobody declared. The limitation is reported with the trajectory, not hidden by this check.
    """
    found, controlled = [], {}                                           # one record PER module: a second disease is not the first one's source
    for row in _rows(trajectory):
        for name, record in ((row.get("state") or {}).get("disease") or {}).items():
            at = record.get("controlled_at")
            if at is not None and name not in controlled:
                controlled[name] = int(at)
            elif at is None and name in controlled:
                found.append(Finding("source_control_is_recorded", VIOLATION, int(row["minute"]),
                                     f"{name}: the source was controlled at minute {controlled[name]} and is uncontrolled again, "
                                     "which no declared mechanism produces (rebleeding is not represented)"))
    return found[:1]


CHECKS = (
    Check("no_effect_before_its_cause", "causality: a treatment's effect never precedes the treatment", check_no_effect_before_its_cause),
    Check("loss_is_not_undone", "the blood and fluid ledger only grows", check_loss_is_not_undone),
    Check("debt_follows_delivery", "the oxygen debt answers delivery against demand, never a pressure", check_debt_follows_delivery),
    Check("perfusion_follows_output_not_pressure", "the refill answers the output deficit, never a pressure threshold",
          check_perfusion_follows_output_not_pressure),
    Check("haemoglobin_follows_red_cells_and_volume", "haemoglobin is a concentration: red cells or the volume moved",
          check_haemoglobin_follows_red_cells_and_volume),
    Check("consciousness_follows_a_mechanism", "consciousness answers its own driver, not the reading of the minute",
          check_consciousness_follows_a_mechanism),
    Check("one_source_for_each_variable", "a variable the authority owns reads the same in both places", check_one_source_for_each_variable),
    Check("cross_engine_divergence", "how far apart the two engines are where neither owns the variable", check_cross_engine_divergence),
    Check("common_variables_respond", "a shared mechanism that never moves is reported, not hidden", check_common_variables_respond),
    Check("no_arrest_is_invented", "a pulse is lost only where the rhythm lost it", check_no_arrest_is_invented),
    Check("source_control_is_recorded", "a controlled source does not become uncontrolled again", check_source_control_is_recorded, DISEASE),
)
CHECK_NAMES = tuple(check.name for check in CHECKS)


def coherence(trajectory: Mapping) -> dict:
    """Run every invariant over one trajectory. Never raises: a check that cannot read its inputs reports nothing."""
    findings: list = []
    unreadable: list = []
    for check in CHECKS:
        try:
            findings.extend(check.run(trajectory))
        except Exception as error:                                       # a check is a reader, never a reason to lose a run
            findings.append(Finding(check.name, LIMITATION, None, f"the check could not run ({type(error).__name__})"))
            unreadable.append(check.name)                                # ...and it is NAMED: a check that did not run protected nothing
    violations = [item for item in findings if item.kind == VIOLATION]
    return {
        "layer_version": LAYER_VERSION, "case_id": trajectory.get("case_id"), "path_id": trajectory.get("path_id"),
        "checks": [{"name": check.name, "protects": check.protects, "mechanism": check.mechanism} for check in CHECKS],
        "findings": [item.to_dict() for item in findings],
        "violations": len(violations),
        "divergences": len([item for item in findings if item.kind == DIVERGENCE]),
        "checks_that_could_not_run": list(unreadable),
        "coherent": not violations and not unreadable,
    }


def divergence_summary(coherences: Sequence[Mapping]) -> dict:
    """Across many trajectories: how often each engine pair disagreed, and on what. The stage's own measurement."""
    by_variable: dict = {}
    by_check: dict = {}
    for item in coherences or ():
        for finding in item.get("findings") or ():
            if finding.get("kind") != DIVERGENCE:
                continue
            check = str(finding.get("check") or "")
            # ``variables`` holds the engine-against-engine measurement, one entry per VARIABLE. Any other divergence is
            # about a mechanism, not about one variable, so it is counted apart under its own check's name: a list of
            # variables that carries a check's name is a list nobody can read.
            where = by_variable if check == "cross_engine_divergence" else by_check
            name = str(finding.get("detail", "")).split(":", 1)[0] if check == "cross_engine_divergence" else check
            entry = where.setdefault(name, {("variable" if where is by_variable else "check"): name, "minutes": 0, "examples": []})
            entry["minutes"] += 1
            if len(entry["examples"]) < 3:
                entry["examples"].append({"case_id": item.get("case_id"), "path_id": item.get("path_id"),
                                          "minute": finding.get("minute"), "detail": finding.get("detail")})
    inert: dict = {}
    for item in coherences or ():
        for finding in item.get("findings") or ():
            if finding.get("kind") != LIMITATION or finding.get("check") != "common_variables_respond":
                continue
            name = str(finding.get("detail", "")).split(":", 1)[0]
            entry = inert.setdefault(name, {"variable": name, "trajectories": 0, "of": len(coherences or ()), "held": []})
            entry["trajectories"] += 1
            where = f"{item.get('case_id')} {item.get('path_id')}"
            if where not in entry["held"]:
                entry["held"].append(where)
    return {"variables": [by_variable[name] for name in sorted(by_variable)],
            "mechanism_divergences": [by_check[name] for name in sorted(by_check)],
            "inert_common_variables": [inert[name] for name in sorted(inert)],
            "checks_that_could_not_run": sorted({name for item in coherences or () for name in item.get("checks_that_could_not_run") or ()}),
            "violations": sum(int(item.get("violations", 0)) for item in coherences or ()),
            "trajectories": len(coherences or ())}
