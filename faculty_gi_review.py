"""Stage 3B · E4: the GI WHOLE-PICTURE FACULTY REVIEW -- the data model and the reviewer's durable state (pure: no Streamlit, no engine, no authority, no common core).

WHAT IT IS. The same review the earlier faculty trajectory reviews give (one page per scenario, the questions
answered blind, a first impression that is LOCKED and can never be edited, an overall judgment, ONE submit that
moves on, a technical summary), run on a NEW versioned set: the SAME ten management paths the faculty already
reviewed, on BOTH upper gastrointestinal bleeding cases, each shown as ONE CLINICAL PICTURE -- pressure, heart
rate, respiratory rate, saturation, capillary refill, haemoglobin and lactate together over time, the
interventions marked on it, what the room showed beside it at each decision point, and the two readings of
consciousness.

WHY BOTH CASES. The stage asks whether the shared mechanisms carry (FD-MANDATE-02). One case cannot answer that,
so every path is shown on both, and a reviewer judges them as separate scenarios.

THE QUESTIONS. The five of every review, the management meaning of the path (Q6, the same question the ten paths
were reviewed with), and ONE new question for this stage: whether the findings fit together as one patient (Q7).
The six grouped decisions of the stage -- heart rate, respiratory rate, saturation, consciousness, perfusion and
control of the source -- are NOT asked per scenario: they are stated once, with the evidence this review
gathers, in ``docs/PHASE3_GI_STAGE_3B_DECISIONS.md``, so that no magnitude is approved without its clinical
consequence (FD-MANDATE-04).

NOTHING OF THE MECHANISM reaches the reviewer: no channel, oxygen debt, tone, grant, snapshot, digest, parameter
or writer. Those live in the set's audit, apart from the items, and the limitations are drawn only in the final
summary. Earlier reviews' sets, logs and records are other files; nothing of them is read or written here.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Mapping, Sequence

import faculty_management_review as fmr
import faculty_tone_review as ftm
import faculty_trajectory_review as ftr
import faculty_trajectory_rereview as rr

VERSION = "GI-WHOLE-PICTURE-REVIEW-2"
ROOT = Path(__file__).resolve().parent
#: The stored set this review runs on. The FIRST representation (``..._REVIEW_SET.json``,
#: ``GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW``) stays where it is, byte for byte: a generated record is never edited in
#: place (FD-RECORD-01..04). This is its SUCCESSOR, generated the same day and before any human review, because the
#: first one made this loader fetch the proposed category from the builder at page time, and that made the runtime
#: reach the common core by a path that is not one of its two declared crossings. The successor carries the category
#: in its own audit; nothing else about the twenty trajectories changed.
FIRST_SET_PATH = ROOT / "docs" / "revision" / "PHASE3_GI_STAGE_3B_REVIEW_SET.json"
FIRST_SET_ID = "GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW"
#: Named SUCCESSOR, not "V2": in ``docs/revision`` a file whose name carries "V2" is what the bleed-rate and
#: joint-feasibility guards forbid (a fabricated FR-G V2 candidate), and those guards keep their exact meaning.
PREVIOUS_SET_PATH = ROOT / "docs" / "revision" / "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR.json"
PREVIOUS_SET_ID = "GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_1"
#: The SECOND successor, generated before any human review, because the first two representations carried a title and
#: a purpose that promise a vasopressor for four trajectories of the 72-year-old woman whose plan never gave it: the
#: plan's steps are conditional and the ten paths were written against the other case's pressures. The trajectories
#: themselves did not change (same physiology, same engines, same twenty courses); what the record now also carries is
#: which steps of each plan the encounter never took, and which course another scenario already recorded. The two
#: earlier files stay where they are, byte for byte (FD-RECORD-01..04).
SET_PATH = ROOT / "docs" / "revision" / "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json"
SET_ID = "GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2"
SET_TYPE = "PHASE3_GI_STAGE_3B_REVIEW_SET"
RECORD_TYPE = "PHASE3_GI_STAGE_3B_REVIEW_RECORD"
SUMMARY_TYPE = "PHASE3_GI_STAGE_3B_REVIEW_SESSION_SUMMARY"
SUBDIR, RECORDS_SUBDIR = "stage_3b_review", "stage_3b_reviews"
#: The stored set, pinned IN CODE. Regenerating the set is a deliberate, reviewed act that changes this line.
PINNED_SET_DIGEST = "16059cb1276e1d1acd0574ad57dde71fe26a3a48116543bffcae5f6f14826cb9"
_PIN = object()
STATEMENT = ("Synthetic development cases. A faculty judgment of stored development trajectories of two upper gastrointestinal bleeds, played through the development model: not a clinical "
             "validation, not a calibrated configuration, not a score, not a resident pilot.")
PATHS = ("A", "B", "C", "D", "E", "F", "G", "H", "I", "J")
CASES = ("gi_bleed_57m", "gi_bleed_72f")
CASE_SHORT = {"gi_bleed_57m": "57-year-old man", "gi_bleed_72f": "72-year-old woman"}
CASE_TITLE = {"gi_bleed_57m": "Upper GI bleed, 57-year-old man", "gi_bleed_72f": "Upper GI bleed, 72-year-old woman"}
CASE_PREFIX = {"gi_bleed_57m": "3B-M", "gi_bleed_72f": "3B-F"}


def scenario_id(case_id: str, path_id: str) -> str:
    return f"{CASE_PREFIX[case_id]}-{path_id}"


SEQUENCE = tuple((scenario_id(case, path), True) for case in CASES for path in PATHS)
SCENARIOS = tuple(identifier for identifier, _ in SEQUENCE)
KIND_CASE, CASE_BANNER, CASE_NOTE = ftm.KIND_CASE, ftm.CASE_BANNER, ftm.CASE_NOTE
CASE_CONTEXT = {
    "gi_bleed_57m": ("A 57-year-old man presents after nearly fainting when standing. He looks pale and says he feels profoundly weak. The findings below are the development model's, "
                     "minute by minute, with what was done marked on them."),
    "gi_bleed_72f": ("A 72-year-old woman presents after vomiting blood at home. She looks pale and unwell. The findings below are the development model's, minute by minute, with what "
                     "was done marked on them."),
}
BASELINE_FACTS = {
    "gi_bleed_57m": ["Upper gastrointestinal bleeding, bleeding throughout.", "No definitive control of the bleeding occurs in any of these trajectories.",
                     "Every trajectory ends at the development boundary, two hours after arrival."],
    "gi_bleed_72f": ["Upper gastrointestinal bleeding, bleeding throughout.", "No definitive control of the bleeding occurs in any of these trajectories.",
                     "Every trajectory ends at the development boundary, two hours after arrival."],
}
BOUNDARY_MESSAGE = fmr.BOUNDARY_MESSAGES[0]
WHAT_IT_IS = ("Ten management paths from the same arrival, on both development cases of the upper gastrointestinal bleed, each recorded as one clinical picture over two hours. The paths, "
              "their priorities and their proposed meanings are the ones already reviewed; what is new is that every finding is shown together instead of the pressure alone.")
COMPLETION_NOTE = fmr.COMPLETION_NOTE
EXTRA_QUESTIONS = ("Q6", "Q7")
REQUIRED_QUESTIONS = tuple(question["id"] for question in ftr.FIRST_PASS) + EXTRA_QUESTIONS
CATEGORY_WORDS = dict(fmr.CATEGORY_WORDS)
#: Which order classes mark an intervention on the chart, and the words used for each.
INTERVENTION_CLASSES = ("fluid", "blood", "norepinephrine", "ppi")
INTERVENTION_WORDS = {"fluid": "fluid", "blood": "red cells", "ppi": "acid suppression", "norepinephrine": "vasopressor"}
#: The clinical variables an item may carry, with the words the page draws and the panel order.
SHOWN_VARIABLES = (
    {"key": "sbp", "label": "Systolic pressure", "units": "mmHg"},
    {"key": "map", "label": "Mean arterial pressure", "units": "mmHg"},
    {"key": "dbp", "label": "Diastolic pressure", "units": "mmHg"},
    {"key": "hr", "label": "Heart rate", "units": "/min"},
    {"key": "respiratory_rate", "label": "Respiratory rate", "units": "/min"},
    {"key": "spo2", "label": "Oxygen saturation", "units": "%"},
    {"key": "crt_s", "label": "Capillary refill", "units": "s"},
    {"key": "hb", "label": "Haemoglobin", "units": "g/dL"},
    {"key": "lactate", "label": "Lactate", "units": "mmol/L"},
)
SHOWN_KEYS = tuple(variable["key"] for variable in SHOWN_VARIABLES)
VARIABLE_WORDS = {variable["key"]: variable["label"] for variable in SHOWN_VARIABLES}
LIMITATION_IDS = ("BLEEDING_NOT_CONTROLLED", "ONLY_THE_BLOOD_PRESSURE_IS_AUTHORITATIVE", "SOME_FINDINGS_DO_NOT_MOVE", "TWO_ENGINES_IN_ONE_ROOM",
                  "CONSCIOUSNESS_HAS_TWO_READINGS", "SOURCE_CONTROL_NOT_REPRESENTED", "RED_CELL_RESPONSE_AT_THE_LOW_END", "SCRIPTED_PATHS")
LIMITATIONS = (
    {"id": LIMITATION_IDS[0], "text": "The bleeding continues in every trajectory: none of them controls it, and each ends at a development boundary before definitive control."},
    {"id": LIMITATION_IDS[1], "text": ("Only the blood pressure is produced with authority by the development model today. Every other finding shown here is computed by the same model but "
                                       "has no authority: the room a resident would see takes it from the earlier engine.")},
    {"id": LIMITATION_IDS[2], "text": ("Under the configuration these trajectories ran with, some findings move much less than a bedside would expect, and some do not move at all: the "
                                       "saturation holds one value in every trajectory, and the respiratory rate and the lactate hold one value in half of them. Where a finding does "
                                       "move, it may still not respond to treatment. Which of these mechanisms should be switched on is the first thing this review is asked about.")},
    {"id": LIMITATION_IDS[3], "text": ("The findings beside each reading are what the earlier engine showed at the same minute. The two differ, and the difference is reported with the "
                                       "review: neither is a reference standard for the other.")},
    {"id": LIMITATION_IDS[4], "text": ("Consciousness is shown twice: as the room showed it, and as the shared mechanism would read it. Neither reaches a resident today, and the choice "
                                       "between them is a faculty decision this review feeds.")},
    {"id": LIMITATION_IDS[5], "text": ("Definitive control of the bleeding and rebleeding after it are not represented in these trajectories. What exists of them, and what is missing, "
                                       "is stated apart from this review.")},
    {"id": LIMITATION_IDS[6], "text": "The pressure response to red cells is at the low end of what was ratified for development (a monitored limitation, not recalibrated)."},
    {"id": LIMITATION_IDS[7], "text": ("Every path is a scripted development path: no resident typed these orders and no resident reasoning is shown. The priorities and the proposed "
                                       "meanings are proposals for faculty review.")},
)
#: Fixed, approved texts that NAME or NEGATE the very words the leak list protects: the boundary message says the
#: patient has NOT recovered and the bleeding has NOT stopped, and the limitations name the heart rate and the
#: authority on purpose, because that is what they are about. They are checked for EQUALITY, never scanned -- the
#: same rule the management review applies to its boundary message. Any other reviewer-facing text is scanned.
FIXED_TEXTS = (BOUNDARY_MESSAGE,) + tuple(entry["text"] for entry in LIMITATIONS)
#: The vital signs this package EXISTS to show. The earlier packages reviewed pressure alone, so their leak list treats a
#: heart rate, a consciousness level and a lactate as something that escaped from the mechanism. Here they are the very
#: things the faculty is asked to judge together, so these three alternatives -- and ONLY these three -- are removed from
#: the inherited list. Everything it protects about the MECHANISM is kept: grant, snapshot, digest, lineage, artifact,
#: shadow, witness, centre reference, the tone constants, the parameters, the titration words and the words that would
#: tell a reviewer the bleeding stopped.
SHOWN_BY_DESIGN = (r"\bHR\b", "consciousness", "lactate")


def _without(pattern: re.Pattern, drop: Sequence[str]) -> re.Pattern:
    """The inherited pattern without the named alternatives. Each must BE there: if the inherited list changes, this fails
    loudly instead of silently widening what may reach a reviewer."""
    parts = pattern.pattern.split("|")
    for word in drop:
        if word not in parts:
            raise ValueError(f"the inherited leak list no longer carries {word!r}: review what may reach a reviewer")
        parts = [part for part in parts if part != word]
    return re.compile("|".join(parts), pattern.flags)


#: Words a reviewer-facing field must never carry: the management review's list (which already folds in the tone
#: review's), less the three vital signs above.
_LEAK = _without(fmr._LEAK, SHOWN_BY_DESIGN)
_LEAK_NAMES = fmr._LEAK_NAMES
_SHOWN_KEYS = ("scenario_id", "short", "title", "kind", "banner", "note", "context", "baseline_facts", "purpose", "arrival", "timeline", "series", "room", "consciousness", "markers", "boundary",
               "not_reached", "same_course_as")
ITEM_KEYS = frozenset(_SHOWN_KEYS) | {"required"}
#: Fields that are legitimately empty: a course with no marker, a plan every step of which was given, a course no
#: other scenario repeats. Everything else missing is a malformed scenario.
_MAY_BE_EMPTY = frozenset({"markers", "not_reached", "same_course_as"})
#: A step of the plan the encounter never took: the order as written and why it never happened.
NOT_REACHED_KEYS = frozenset({"n", "order", "why"})
#: The arrival as the item carries it. The level of consciousness is named ``consciousness`` here, as every other
#: field of this package names it (the series, the table, the words): the legacy engine's own field name belongs to
#: the engine, not to a reviewer's screen.
ARRIVAL_KEYS = frozenset({"sbp", "dbp", "map", "spo2", "rr", "hr", "consciousness", "hb", "lactate"})
#: A turn of this package carries one field more than the earlier reviews: what the model EXPECTS of that action,
#: taken verbatim from the already certified management trace. The observed response is the figure itself.
ROW_KEYS = frozenset(rr.ROW_KEYS) | {"expected"}
POINT_KEYS = frozenset({"minute", "value"})
#: The latest minute a series may start at: the shared mechanism derives from minute 1, so 0 and 1 are the
#: encounter's own beginning and anything later is a cropped chart.
FIRST_MINUTE = 1
ROOM_KEYS = frozenset({"minute", "room", "core"})
CONSCIOUSNESS_KEYS = frozenset({"minute", "room", "shared_mechanism"})
MARKER_KEYS = frozenset({"minute", "label"})
BOUNDARY_KEYS = frozenset({"minute", "message"})
LIMITATION_KEYS = frozenset({"id", "text"})


def intervention_label(order_class: Any, order_text: Any) -> str | None:
    """The words an intervention is marked with on the chart: the kind of treatment, never a rate or a dose."""
    return INTERVENTION_WORDS.get(str(order_class or ""))


def _seal_digest(value: Any) -> str:
    return ftm._seal_digest(value)


def _exact(value: Any, keys: frozenset) -> bool:
    return isinstance(value, dict) and set(value) == keys


def _scan(value: Any) -> str | None:
    text = json.dumps(value, sort_keys=True)
    found = _LEAK.search(text) or _LEAK_NAMES.search(text)
    return found.group(0) if found else None


# -- the stored set ---------------------------------------------------------------------------------------------------------------------------------------------------------------
def item_problems(item: Mapping) -> list:
    """Why a stored scenario cannot be reviewed. Empty means it can. A malformed item is a problem, never an exception."""
    identifier = item.get("scenario_id") if isinstance(item, dict) else None
    try:
        return _item_problems(item)
    except Exception as error:
        return [f"{identifier or 'a scenario'}: the stored scenario cannot be checked ({type(error).__name__})"]


def _item_problems(item: Any) -> list:
    if not isinstance(item, dict):
        return ["a stored scenario is not an object"]
    body, problems = dict(item), []
    identifier = body.get("scenario_id")
    if identifier not in SCENARIOS:
        return [f"{identifier or 'a scenario'} is not in the review set"]
    if set(body) != ITEM_KEYS:
        return [f"{identifier}: it does not have exactly the stored keys of a scenario (extra: {sorted(set(body) - ITEM_KEYS)}, missing: {sorted(ITEM_KEYS - set(body))})"]
    for key in _SHOWN_KEYS:
        if body[key] in (None, "", [], {}) and key not in _MAY_BE_EMPTY:
            problems.append(f"{identifier}: {key} is missing")
    if problems:
        return problems
    strings = ("short", "title", "kind", "banner", "note", "context", "purpose")
    if (not all(isinstance(body[key], str) for key in strings)
            or not all(isinstance(body[key], list) for key in ("timeline", "room", "consciousness", "markers", "baseline_facts", "not_reached"))
            or not isinstance(body["series"], dict)
            or any(not isinstance(fact, str) or not fact for fact in body["baseline_facts"])):
        return [f"{identifier}: a field has the wrong type"]
    if (not _exact(body["arrival"], ARRIVAL_KEYS) or any(not _exact(row, ROW_KEYS) for row in body["timeline"])
            or any(not _exact(row, ROOM_KEYS) for row in body["room"]) or any(not _exact(row, CONSCIOUSNESS_KEYS) for row in body["consciousness"])
            or any(not _exact(marker, MARKER_KEYS) for marker in body["markers"]) or not _exact(body["boundary"], BOUNDARY_KEYS)):
        return [f"{identifier}: the arrival, a timeline row, a room row, a consciousness row, a marker or the boundary does not have exactly the stored keys"]
    if body["kind"] != KIND_CASE or body["banner"] != CASE_BANNER or body["note"] != CASE_NOTE:
        problems.append(f"{identifier}: an authored case must carry its own label")
    if list(body.get("required") or ()) != list(REQUIRED_QUESTIONS):
        problems.append(f"{identifier}: every scenario of this package asks exactly its questions")
    if any(not isinstance(row.get("expected"), str) or not row["expected"] for row in body["timeline"]):
        problems.append(f"{identifier}: a turn does not say what the model expects of it")
    problems += _plan_problems(identifier, body)
    problems += _series_problems(identifier, body)
    boundary = dict(body["boundary"])
    if boundary["message"] != BOUNDARY_MESSAGE or not isinstance(boundary["minute"], int):
        problems.append(f"{identifier}: the boundary is not the development boundary of this package")
    rows = list(body["timeline"])
    if [row.get("n") for row in rows] != list(range(1, len(rows) + 1)):
        problems.append(f"{identifier}: the rows of what was done are not numbered in order")
    if any(marker["minute"] not in {row["minute"] for row in rows} for marker in body["markers"]):
        problems.append(f"{identifier}: a marker is not at the minute of an action")
    shown = {key: value for key, value in body.items() if key != "boundary"}
    found = _scan(shown)
    if found:
        problems.append(f"{identifier}: a reviewer-facing field carries '{found}'")
    return problems


def _plan_problems(identifier: Any, body: Mapping) -> list:
    """A scenario must say which of its plan's steps the encounter never took, and whose course it repeats.

    This is what keeps a title honest. The plan's steps are conditional, so a plan written for one case can leave its
    order ungiven on the other, and a reviewer would then answer the questions about an action the patient never
    received. The record carries it; the screen shows it before the first impression is locked.
    """
    problems, rows = [], body["not_reached"]
    if any(not _exact(row, NOT_REACHED_KEYS) for row in rows):
        return [f"{identifier}: a step the encounter never took does not have exactly the stored keys"]
    if ([row["n"] for row in rows] != list(range(1, len(rows) + 1))
            or any(not isinstance(row[key], str) or not row[key] for row in rows for key in ("order", "why"))):
        problems.append(f"{identifier}: the steps the encounter never took are not numbered in order with an order and a reason")
    given = {str(row.get("action")) for row in body["timeline"]}
    if any(row["order"] in given for row in rows):
        problems.append(f"{identifier}: a step it says the encounter never took is one of the turns the encounter ran")
    other = body["same_course_as"]
    if other is not None and (not isinstance(other, str) or other not in SCENARIOS or other == identifier):
        problems.append(f"{identifier}: the scenario it says it repeats is not another scenario of this set")
    return problems


def _series_problems(identifier: Any, body: Mapping) -> list:
    """The series are the picture: every one of them must be a series of this encounter's own minutes."""
    problems, series = [], dict(body["series"])
    if not series or any(key not in SHOWN_KEYS for key in series):
        return [f"{identifier}: the series are not the clinical variables of this package"]
    # The package exists to show the WHOLE picture, so a set that lost a finding is not this package: every shown
    # variable must be there, not only the pressure.
    missing = [key for key in SHOWN_KEYS if key not in series]
    if missing:
        problems.append(f"{identifier}: the series of {', '.join(missing)} are missing")
    spine = None
    for key, points in series.items():
        if not isinstance(points, list) or not points or any(not _exact(point, POINT_KEYS) for point in points):
            return problems + [f"{identifier}: the series of {key} does not have exactly the stored keys"]
        minutes = [point["minute"] for point in points]
        # The encounter's own minutes: the shared mechanism derives minute 1 onwards, so the first stored point is the
        # first minute of the encounter, never a later one. A series that starts at the chart's step has been cropped.
        if not isinstance(minutes[0], int) or minutes[0] > FIRST_MINUTE or minutes[0] < 0 or any(
                not isinstance(a, int) or not isinstance(b, int) or b <= a for a, b in zip(minutes, minutes[1:])):
            problems.append(f"{identifier}: the minutes of {key} do not start at the first minute of the encounter and increase")
        if spine is None:
            spine = minutes
        elif minutes != spine:
            problems.append(f"{identifier}: the series of {key} is not on the same minutes as the others")
        if any(point["value"] is not None and not isinstance(point["value"], (int, float)) for point in points):
            problems.append(f"{identifier}: a value of {key} is not a number")
    arrival = dict(body["arrival"])
    first = {key: (series[key][0]["value"] if key in series else None) for key in ("sbp", "dbp", "map")}
    if any(first[key] is not None and arrival.get(key) is not None and abs(float(first[key]) - float(arrival[key])) > 1.0 for key in first):
        problems.append(f"{identifier}: the first point of the pressure is not the arrival pressure")
    return problems


def _limitation_problems(limitations: Any) -> list:
    if (not isinstance(limitations, list) or [entry.get("id") if isinstance(entry, dict) else None for entry in limitations] != list(LIMITATION_IDS)
            or any(not _exact(entry, LIMITATION_KEYS) or not isinstance(entry["text"], str) or not entry["text"] for entry in limitations)):
        return ["the limitations of the review are not the ones the review states"]
    return []


def load_set(path: Path | None = None, *, expected_digest: Any = _PIN) -> dict:
    """The stored set, verified. ``{"ok", "problems", "digest", "items", "limitations", "categories", "audit"}``. Never raises."""
    result: dict = {"ok": False, "problems": [], "digest": None, "items": {}, "limitations": [], "categories": {}, "audit": {}}
    try:
        record = json.loads(Path(path or SET_PATH).read_text(encoding="utf-8"))
    except Exception as error:
        return {**result, "problems": [f"the review set cannot be read ({type(error).__name__})"]}
    if not isinstance(record, dict):
        return {**result, "problems": ["the review set is not the stored one (it is not a record)"]}
    claimed = record.get("record_digest")
    rest = {key: value for key, value in record.items() if key != "record_digest"}
    try:
        recomputes = record.get("record_type") == SET_TYPE and claimed == _seal_digest(rest)
    except (TypeError, ValueError):
        recomputes = False
    if not recomputes:
        return {**result, "problems": ["the review set is not the stored one (its digest does not recompute)"]}
    pin = PINNED_SET_DIGEST if expected_digest is _PIN else expected_digest
    if pin is not None and claimed != pin:
        return {**result, "problems": ["the review set is not the pinned one (a re-signed or regenerated set is refused until its digest is pinned in code)"]}
    listed = record.get("items")
    if record.get("set_id") != SET_ID or not isinstance(listed, list) or any(not isinstance(item, dict) for item in listed) or [item.get("scenario_id") for item in listed] != list(SCENARIOS):
        return {**result, "problems": ["the review set does not hold exactly its scenarios in order"]}
    problems = [problem for item in listed for problem in item_problems(item)]
    audit = record.get("audit")
    if not isinstance(audit, dict):
        return {**result, "problems": problems + ["the review set does not hold its audit as a record"]}
    problems += _limitation_problems(record.get("limitations"))
    try:
        # The proposed category is READ FROM THE RECORD, never fetched from the builder at page time: the reviewer is
        # shown the meaning the set was generated with, and this module imports nothing of the engine, the authority,
        # the core or the tools that reach them (the runtime's only declared crossings into the core stay the two).
        categories = {entry["scenario_id"]: CATEGORY_WORDS[entry["category_proposed"]] for entry in audit.get("scenarios") or ()}
    except Exception as error:
        return {**result, "problems": problems + [f"the proposed categories cannot be checked ({type(error).__name__})"]}
    if problems:
        return {**result, "problems": problems}
    items = {item["scenario_id"]: dict(item, extra_questions=list(EXTRA_QUESTIONS)) for item in listed}
    return {"ok": True, "problems": [], "digest": claimed, "items": items, "limitations": [dict(entry) for entry in record["limitations"]],
            "categories": categories, "audit": dict(audit)}


# -- what the reviewer is shown --------------------------------------------------------------------------------------------------------------------------------------------------
def blind_view(item: Mapping) -> dict:
    """EVERYTHING the reviewer sees for a scenario. There is no other view: no proposed category, no audit, no mechanism."""
    return {"scenario_id": item["scenario_id"], "short": item["short"], "title": item["title"], "kind": item["kind"], "banner": item["banner"], "note": item["note"],
            "context": item["context"], "baseline_facts": list(item["baseline_facts"]), "purpose": item["purpose"], "arrival": dict(item["arrival"]),
            "timeline": [dict(row) for row in item["timeline"]], "series": {key: [dict(point) for point in points] for key, points in dict(item["series"]).items()},
            "room": [dict(row) for row in item["room"]], "consciousness": [dict(row) for row in item["consciousness"]],
            "markers": [dict(marker) for marker in item["markers"]], "boundary": dict(item["boundary"]), "halted": False, "stop_minute": None,
            "not_reached": [dict(row) for row in item["not_reached"]], "same_course_as": item["same_course_as"],
            "questions": [dict(question, choices=list(question["choices"])) for question in ftr.required_questions(item)[0]]}


def sequence(items: Mapping) -> list:
    return [{"scenario_id": identifier, "required": required} for identifier, required in SEQUENCE if identifier in items]


def panels(item: Mapping) -> list:
    """The variables this scenario can draw, in the order the page draws them."""
    series = dict(item.get("series") or {})
    return [dict(variable, points=[dict(point) for point in series[variable["key"]]]) for variable in SHOWN_VARIABLES if variable["key"] in series]


# -- the durable review ----------------------------------------------------------------------------------------------------------------------------------------------------------
class Stage3BReviewLog(rr.ReReviewLog):
    """The durable state of ONE reviewer on ONE scenario of this set: the blind review's append-only, hash-chained, locked event log, in this review's own files."""

    SUBDIR_NAME, RECORDS_NAME = SUBDIR, RECORDS_SUBDIR

    def _stem(self) -> str:
        return f"{self.item['scenario_id']}__{SET_ID}__{self.set_digest[:12]}__{self.item_digest}"

    def _record(self, state: Mapping) -> dict:
        trajectory = dict(_audit_of(self.audit, self.item["scenario_id"])).get("trajectory_digest")
        body = {"record_type": RECORD_TYPE, "version": VERSION, "reviewer_ref": self.reviewer, "reviewer_role": self.account.get("role"), "set_id": SET_ID,
                "scenario_id": self.item["scenario_id"],
                "linkage": {"set_digest": self.set_digest, "item_digest": self.item_digest, "trajectory_digest": trajectory},
                "first_pass": {"answers": dict(state["locked_answers"] or state["blind"]),
                               "comment": state["locked_comment"] if state["locked_comment"] is not None else state["blind_comment"],
                               "locked_at": state["locked_at"], "answers_at_lock": dict(state["locked_answers"] or state["blind"])},
                "overall": {"judgment": state["overall"], "comment": state["overall_comment"]},
                "comparator_shown": False, "event_log_head": state["head"], "statement": STATEMENT}
        body["record_id"] = ftr._digest(body)[:16]
        return body


def _audit_of(audit: Any, scenario_id_value: str) -> dict:
    for entry in dict(audit or {}).get("scenarios") or ():
        if dict(entry).get("scenario_id") == scenario_id_value:
            return dict(entry)
    return {}


def _as_dict(value: Any) -> dict:
    return dict(value) if isinstance(value, dict) else {}


def record_problems(record: Mapping, state: Mapping, log: Stage3BReviewLog) -> list:
    """Why a record cannot be counted: it must recompute its identity, belong to THIS reviewer, scenario, set and item, and AGREE field by field with the log that closed it."""
    if not isinstance(record, dict):
        return ["the record is not a record"]
    problems = []
    body = {key: value for key, value in record.items() if key != "record_id"}
    link, first, overall = (_as_dict(record.get("linkage")), _as_dict(record.get("first_pass")), _as_dict(record.get("overall")))
    if record.get("record_type") != RECORD_TYPE or record.get("record_id") != ftr._digest(body)[:16]:
        problems.append("the record does not recompute its identity")
    if record.get("scenario_id") != log.item["scenario_id"] or record.get("reviewer_ref") != log.reviewer or record.get("set_id") != SET_ID:
        problems.append("the record belongs to another scenario, reviewer or set")
    if link.get("set_digest") != log.set_digest or link.get("item_digest") != log.item_digest:
        problems.append("the record is linked to another review set or item")
    if record.get("record_id") != state.get("record_id") or record.get("event_log_head") != state.get("submitted_prev"):
        problems.append("the record is not the one that closed the event log")
    if (_as_dict(first.get("answers_at_lock")) != dict(state.get("locked_answers") or {}) or _as_dict(first.get("answers")) != dict(state.get("locked_answers") or {})
            or first.get("comment") != state.get("locked_comment") or first.get("locked_at") != state.get("locked_at")):
        problems.append("the record's first pass differs from the log")
    if overall.get("judgment") != state.get("overall") or overall.get("comment") != state.get("overall_comment") or record.get("comparator_shown") is not False:
        problems.append("the record's overall judgment differs from the log")
    return problems


# -- progress and the final summary ------------------------------------------------------------------------------------------------------------------------------------------------
def progress(logs: Mapping[str, Stage3BReviewLog], order: Sequence[Mapping]) -> dict:
    return ftr.progress(logs, order)


def summarize(root: Path, reviewer: str, items: Mapping, order: Sequence[Mapping], set_digest: str, audit: Mapping | None = None,
              limitations: Sequence[Mapping] = (), categories: Mapping | None = None, *, bundles: Any = None) -> dict:
    """The technical session summary, derived ONLY from records on disk that VERIFY against the log that closed them. It tabulates; it never scores or interprets."""
    submitted, technical, counts = [], [], {choice: 0 for choice in ftr.OVERALL}
    for entry in order:
        identifier, item = entry["scenario_id"], items[entry["scenario_id"]]
        log = Stage3BReviewLog(root, reviewer, item, set_digest=set_digest, audit=audit, bundles=bundles)
        state = log.state()
        record = ftr.read_record(log.record_path) if log.record_path.exists() else None
        if state["status"] == "UNREADABLE":
            technical.append(f"{identifier}: the saved answers cannot be read")
            continue
        if not state["submitted"]:
            if record is not None:
                technical.append(f"{identifier}: a record exists but the review was never closed (an interrupted submit)")
            continue
        if record is None:
            technical.append(f"{identifier}: the record of a submitted review is missing")
            continue
        try:
            problems = record_problems(record, state, log)
        except Exception as error:
            problems = [f"the record cannot be checked ({type(error).__name__})"]
        if problems:
            technical.extend(f"{identifier}: {problem}" for problem in problems)
            continue
        judgment = record["overall"]["judgment"]
        counts[judgment] = counts.get(judgment, 0) + 1
        first = record["first_pass"]
        submitted.append({"scenario_id": identifier, "title": item["title"], "record_id": record["record_id"], "overall": judgment,
                          "overall_comment": record["overall"].get("comment") or "", "first_pass": dict(first.get("answers") or {}),
                          "first_pass_comment": first.get("comment") or "", "locked_at": first.get("locked_at"), "linkage": _as_dict(record.get("linkage"))})
    reviewed = [row["scenario_id"] for row in submitted]
    complete = reviewed == [entry["scenario_id"] for entry in order]
    for row in submitted:
        row["proposed_category"] = dict(categories or {}).get(row["scenario_id"]) if complete else None
    body = {"record_type": SUMMARY_TYPE, "version": VERSION, "reviewer_ref": reviewer, "set_id": SET_ID, "review_set_digest": set_digest,
            "scenarios_offered": [entry["scenario_id"] for entry in order], "scenarios_reviewed": reviewed, "complete": complete,
            "judgments": counts, "scenarios": submitted, "technical_problems": technical,
            "comments": [{"scenario_id": row["scenario_id"], "overall": row["overall"], "text": text, "stage": stage} for row in submitted
                         for stage, text in (("first pass", row["first_pass_comment"]), ("overall", row["overall_comment"])) if text],
            "limitations": [dict(entry) for entry in limitations] if complete else [],
            "statement": STATEMENT + " The counts are the reviewer's own judgments, tabulated; the software has not interpreted them."}
    return {**body, "summary_digest": ftr._digest(body)[:16]}


def write_summary(root: Path, summary: Mapping) -> dict:
    return ftr.write_summary(root, summary, subdir=SUBDIR)
