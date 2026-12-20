"""P3-558 (stage 3B, E2/E3): the WHOLE-PICTURE GI trajectories and the coherence invariants that protect them.

WHAT THIS PROTECTS.

* The stored review set is the pinned one, it is what the live code regenerates, and it holds the ten reviewed
  management paths on BOTH hemorrhage cases as one clinical picture (pressure, heart rate, respiratory rate,
  saturation, capillary refill, consciousness, haemoglobin, lactate), with the interventions marked.
* A reviewer's item carries clinical values only: the mechanism, the channels, the snapshot and grant identities,
  the coherence findings and the proposed categories stay in the record's ``audit``, apart from the items.
* The invariants are MECHANISMS, not clinical presentations: each one names the mechanism it protects, each one
  BITES when the mechanism is broken, and none of them demands one presentation (hypotension need not obtund, a
  normal pressure need not perfuse).
* The stage's own measurement is recorded and not hidden: where the two engines disagree, and which shared
  mechanisms are inert under the live GI profile.
"""
import ast
import json
import re
from pathlib import Path

import development_trajectory as dt
import faculty_gi_review as fgr
import historical_records as hr
import test_gi_management_trace_paths as paths
import test_gi_stage3b_set as builder

ROOT = Path(__file__).resolve().parent
LOADED = fgr.load_set()
STORED = json.loads(fgr.SET_PATH.read_text(encoding="utf-8"))
ITEMS = LOADED["items"]
AUDITS = {entry["scenario_id"]: entry for entry in STORED["audit"]["scenarios"]}

#: The generating code's fingerprints WHEN THE SET WAS GENERATED (published at 1ee0fde). Its code fingerprint is the one the
#: record names, which the test below checks: this pin is verifiable, not asserted. What changed afterwards, and why: the
#: common core (the fourth amendment, PHASE2_AMENDMENT_4), the three authority and norepinephrine modules that rebound their
#: grants to it, and this builder, repointed to read the newest stage. No clinical value of the twenty trajectories moved.
GENERATING_CODE_AT_GENERATION = {
    "clinical_core": "867bac09e09bb5c04629e73fbbdec0f7e1f100da17ef8966f580ba91067a7c9c",
    "development_management_trace.py": "287943dd8d13d3c7341ad0d05b21dbb0a2b6da16166622bcf841f2ce659ef5c9",
    "development_trajectory.py": "8105976005be5a7db04a69d3db3664e3bca1ab31da79e76c3d74be431963f5a1",
    "excluded_review_modules": ["faculty_gi_review.py", "faculty_gi_review_ui.py", "faculty_management_review.py",
                               "faculty_management_review_ui.py"],
    "family_engine.py": "60b24ec7191845daa26b20c4a163af0bec39a42f9d6ce98eacb57f2170404ed1",
    "family_parser.py": "39308bfd456f3b8443d9050bf9917ed3d7c47cd2a0086484dae113417b50d1c5",
    "pilot_acceptance.py": "e682d0906c916c4b928e5448a62b70c6efe943203f8756beceaf1b1e76a04ae8",
    "runtime_authority.py": "b83964f9f4a823f18efb440a6b21541d9f9f7633d8852ff350e0f4fca46daa5d",
    "runtime_ne_authority.py": "8d131b6909064b0493fd4dcf3e6597fdbb5c752d86e8b0b1afbdfe6ea8592b41",
    "runtime_ne_grant.py": "4d07aad8dec9cc40c072a2afebc246c582a362a646d9f491993adb0d9809a181",
    "runtime_pressure_snapshot.py": "ed1e2801275a162a54bd480b48c9827c2fb7d537193dffea36f209afcb0a1a0f",
    "runtime_shadow.py": "83b8a0fe191f9bec04472b3563645ba46693ab5805ee18bbd65e80ceb72d6f80",
    "runtime_shadow_families.py": "62e02c80c96ea1ad5f06d737df9d65b58670db699f57b4c149f1edafffafd8d0",
    "runtime_tone_snapshot.py": "346fa925464d45a7d3831c9e5abf808e86fedf1c53e22614e99078314de812e3",
    "test_gi_management_trace_paths.py": "98f6a9a839e29d6f8c3ee4de530613552ae91e400f01c9d98d3dc3fdfd047780",
    "test_gi_stage3b_set.py": "c28c003bf81aef3445ec759d4a22bc88746f9fc178033f0e4c1e088cff9a35d8",
}
#: The two per-scenario digests that bind the authority LAYER (the artifact's seal names the layer digest, and the trace
#: carries the artifact digest): they move with any layer source and carry no clinical value.
LAYER_BOUND_DIGESTS = frozenset({"artifact_digest", "trace_digest"})


def _without_layer_bound_digests(audit: dict) -> dict:
    """The audit without the two digests that bind the layer, which is everything of it that a clinical reader reads."""
    return {**audit, "scenarios": [{key: value for key, value in entry.items() if key not in LAYER_BOUND_DIGESTS}
                                   for entry in audit["scenarios"]]}


def _minutes(variable: str, values: list, *, start: int = 1, step: int = 1) -> list:
    """A trajectory's minutes in the shape ``core_series`` builds, with ONE variable set by hand: the smallest input an
    invariant can be run on. ``observables`` is what the picture draws, ``mechanism`` the channels, ``state`` the core's
    own record (its blood ledger, its oxygen debt D and its volume V)."""
    return [{"minute": start + index * step, "observables": {variable: value}, "mechanism": {},
             "state": {"blood": {}, "aux": {}}, "overlay": None, "legacy": None} for index, value in enumerate(values)]


def _trajectory(minutes: list, **more) -> dict:
    body = {"layer_version": dt.LAYER_VERSION, "case_id": "gi_bleed_57m", "path_id": "X", "variables": [], "minutes": minutes,
            "interventions": [], "steps_given": [], "decision_points": [], "horizon_min": minutes[-1]["minute"] if minutes else 0}
    body.update(more)
    return body


# -- A: the stored set -------------------------------------------------------------------------------------------
def test_a1_the_stored_set_is_the_pinned_one_and_holds_both_cases_on_the_ten_reviewed_paths():
    assert LOADED["ok"] and LOADED["problems"] == [], LOADED["problems"][:8]
    assert LOADED["digest"] == fgr.PINNED_SET_DIGEST == STORED["record_digest"]
    assert STORED["set_id"] == fgr.SET_ID == "GI_STAGE_3B_WHOLE_PICTURE_FACULTY_REVIEW_SUCCESSOR_2"
    assert list(ITEMS) == list(fgr.SCENARIOS) == [entry["scenario_id"] for entry in STORED["order"]]
    assert len(ITEMS) == len(builder.CASES) * len(paths.PATH_IDS) == 20
    for case_id in builder.CASES:
        for path_id in paths.PATH_IDS:
            assert fgr.scenario_id(case_id, path_id) in ITEMS


def test_a2_the_stored_set_is_what_the_live_code_regenerates():
    """A generated record is immutable (FD-RECORD-01): the record names the code it was made with, that code regenerates
    the twenty trajectories UNCHANGED under the live core, and under the SAME generating code the regeneration is the
    stored content field by field. The fourth amendment moved the core digest and three authority modules; what it did
    NOT move is any clinical value of any trajectory, which is what this holds."""
    assert hr.code_fingerprint(GENERATING_CODE_AT_GENERATION) == (STORED["provenance"] or {})["generating_code_fingerprint"], \
        "the pin above is the generating code the record names"
    assert hr.same_generating_code(STORED, GENERATING_CODE_AT_GENERATION), "the stored set names the generating code it was made with"
    again = json.loads(json.dumps(builder.reproduce(), default=str))
    assert again["items"] == STORED["items"], "the twenty trajectories regenerate identically: no clinical value moved"
    assert _without_layer_bound_digests(again["audit"]) == _without_layer_bound_digests(STORED["audit"]), \
        "the audit regenerates identically but for the two digests that bind the layer"
    if hr.same_generating_code(STORED, builder.generating_code()):
        assert {key: value for key, value in STORED.items() if key != "record_digest"} == {key: value for key, value in again.items() if key != "record_digest"}
        assert again["record_digest"] == STORED["record_digest"]


def test_a3_the_record_is_indexed_and_its_bytes_are_the_pinned_ones():
    index = json.loads((ROOT / hr.INDEX_PATH).read_text(encoding="utf-8"))
    entry = index["records"][fgr.SET_PATH.name]
    assert entry["class"] == hr.VERSIONED and entry["record_digest"] == fgr.PINNED_SET_DIGEST
    assert entry["file_sha256"] == hr.file_sha256(fgr.SET_PATH) and entry["record_id"] == fgr.SET_ID
    assert hr.index_problems(str(ROOT)) == []


def test_a3b_the_set_is_a_successor_and_the_record_it_succeeds_is_still_there_byte_for_byte():
    """A generated record is never edited in place (FD-RECORD-01..04): the first representation of this set stays where
    it is and this one NAMES it, with that file's digest, which the index's own succession check verifies."""
    index = json.loads((ROOT / hr.INDEX_PATH).read_text(encoding="utf-8"))
    chain = ((fgr.FIRST_SET_PATH, fgr.FIRST_SET_ID), (fgr.PREVIOUS_SET_PATH, fgr.PREVIOUS_SET_ID))
    for path, record_id in chain:                                       # every earlier representation is still there, unedited
        entry = index["records"][path.name]
        assert entry["class"] == hr.VERSIONED and entry["record_id"] == record_id
        assert entry["file_sha256"] == hr.file_sha256(path), f"{path.name} was edited"
        older = json.loads(path.read_text(encoding="utf-8"))
        assert hr.record_problems(older) == [] and older["provenance"]["record_id"] == record_id
        assert [item["scenario_id"] for item in older["items"]] == [item["scenario_id"] for item in STORED["items"]]
    # and this one names the NEWEST of them, not the first: first -> successor 1 -> successor 2
    previous = index["records"][fgr.PREVIOUS_SET_PATH.name]
    assert dict(STORED["provenance"]["supersedes"] or {}) == {"record": fgr.PREVIOUS_SET_PATH.name, "file_sha256": previous["file_sha256"]}
    # the twenty trajectories are the SAME trajectories: what the successor adds is the plan block, nothing else
    older = json.loads(fgr.PREVIOUS_SET_PATH.read_text(encoding="utf-8"))

    def _without_the_plan_block(record):
        return [{key: value for key, value in item.items() if key not in ("not_reached", "same_course_as")} for item in record["items"]]
    assert _without_the_plan_block(older) == _without_the_plan_block(STORED)
    assert older["audit"]["coherence_summary"] == STORED["audit"]["coherence_summary"]


def test_a4_an_item_carries_the_whole_picture_and_nothing_of_the_mechanism():
    for identifier, item in ITEMS.items():
        view = fgr.blind_view(item)
        # The boundary message is the fixed approved text that NEGATES those words ("does not mean that the patient has
        # recovered..."), so it is checked for equality, never scanned -- exactly as the loader does it.
        assert view["boundary"]["message"] == fgr.BOUNDARY_MESSAGE, identifier
        scanned = {key: value for key, value in view.items() if key != "boundary"}
        assert fgr._scan(scanned) is None, (identifier, fgr._scan(scanned))
        shown = {panel["key"] for panel in fgr.panels(item)}
        assert {"sbp", "map", "dbp", "hr", "respiratory_rate", "spo2", "crt_s", "hb", "lactate"} <= shown, (identifier, sorted(shown))
        assert item["consciousness"] and item["room"], identifier
        text = json.dumps(scanned)
        for token in ("trajectory_digest", "coherence", "mechanism_minutes", "channels", "oxygen", "proposed_category", "path_id"):
            assert token not in text, (identifier, token)


def test_a5_the_audit_keeps_the_mechanism_the_coherence_and_the_categories_apart_from_the_items():
    assert set(AUDITS) == set(fgr.SCENARIOS)
    for identifier, audit in AUDITS.items():
        assert audit["trajectory_digest"] and audit["artifact_digest"] and audit["trace_digest"]
        assert audit["coherence"]["layer_version"] == dt.LAYER_VERSION
        assert audit["mechanism_minutes"] and all("state" in row for row in audit["mechanism_minutes"])
    assert set(LOADED["categories"]) == set(fgr.SCENARIOS)


def test_a6_the_series_of_an_item_are_the_encounter_s_own_minutes_from_its_first_one():
    for identifier, item in ITEMS.items():
        spine = None
        for key, points in item["series"].items():
            minutes = [point["minute"] for point in points]
            assert minutes[0] <= fgr.FIRST_MINUTE, (identifier, key, minutes[0])
            assert minutes == sorted(set(minutes)), (identifier, key)
            assert minutes[-1] == item["boundary"]["minute"], (identifier, key)
            spine = spine or minutes
            assert minutes == spine, (identifier, key)


# -- B: the invariants are mechanisms, and they bite --------------------------------------------------------------
def test_b1_every_check_names_the_mechanism_it_protects_and_only_one_of_them_is_the_disease_s():
    assert [check.name for check in dt.CHECKS] == list(dt.CHECK_NAMES)
    assert all(check.protects and check.run for check in dt.CHECKS)
    disease = [check.name for check in dt.CHECKS if check.mechanism == dt.DISEASE]
    assert disease == ["source_control_is_recorded"], disease
    assert all(check.mechanism in (dt.COMMON, dt.DISEASE, dt.CASE) for check in dt.CHECKS)
    assert {variable.mechanism for variable in dt.VARIABLES} == {dt.COMMON}, "every variable of the picture is a COMMON mechanism"


def test_b2_the_twenty_stored_trajectories_break_no_mechanism():
    summary = STORED["audit"]["coherence_summary"]
    assert summary["trajectories"] == len(fgr.SCENARIOS) == 20
    assert summary["violations"] == 0
    for identifier, audit in AUDITS.items():
        assert audit["coherence"]["coherent"] is True and audit["coherence"]["violations"] == 0, identifier
        assert [check["name"] for check in audit["coherence"]["checks"]] == list(dt.CHECK_NAMES), identifier


def test_b3_the_measurement_is_recorded_not_hidden():
    """The stage measures two things and states both: where the engines disagree, and which shared mechanisms never move."""
    summary = STORED["audit"]["coherence_summary"]
    disagree = {entry["variable"]: entry["minutes"] for entry in summary["variables"]}
    assert {"hr", "respiratory_rate", "crt_s", "consciousness"} <= set(disagree), sorted(disagree)
    assert all(entry["examples"] for entry in summary["variables"])
    inert = {entry["variable"]: entry["trajectories"] for entry in summary["inert_common_variables"]}
    assert inert.get("spo2") == 20 and inert.get("respiratory_rate") and inert.get("lactate"), inert
    assert all(entry["of"] == 20 for entry in summary["inert_common_variables"])


def test_b4_causality_an_effect_never_precedes_its_cause():
    moved = _minutes("sbp", [90.0, 110.0, 112.0])
    for row, cells in zip(moved, (0.0, 300.0, 300.0)):
        row["state"]["blood"] = {"transfused_red_cells": cells}
    clean = dt.coherence(_trajectory(moved, interventions=[{"minute": 2, "class": "blood", "order": "transfuse 1 unit"}]))
    early = dt.coherence(_trajectory(moved, interventions=[{"minute": 3, "class": "blood", "order": "transfuse 1 unit"}]))
    assert clean["violations"] == 0, clean["findings"]
    assert any(finding["check"] == "no_effect_before_its_cause" for finding in early["findings"] if finding["kind"] == dt.VIOLATION)


def test_b5_the_ledger_of_what_was_lost_only_grows():
    rows = _minutes("sbp", [90.0, 90.0])
    rows[0]["state"]["blood"] = {"shed_ml": 400.0}
    rows[1]["state"]["blood"] = {"shed_ml": 300.0}
    found = dt.coherence(_trajectory(rows))
    assert any(finding["check"] == "loss_is_not_undone" for finding in found["findings"] if finding["kind"] == dt.VIOLATION)


def test_b6_the_oxygen_debt_answers_delivery_not_a_pressure():
    rows = _minutes("sbp", [70.0, 120.0])
    for row, delivery, debt in zip(rows, (1.4, 1.4), (2.0, 4.0)):
        row["mechanism"] = {"delivery_rel": delivery}
        row["state"] = {"blood": {}, "aux": {"oxygen_demand": 1.0}, "D": debt}
    found = dt.coherence(_trajectory(rows))
    assert any(finding["check"] == "debt_follows_delivery" for finding in found["findings"] if finding["kind"] == dt.VIOLATION), found["findings"]


def test_b7_the_refill_answers_the_output_deficit_not_a_pressure_threshold():
    rows = _minutes("crt_s", [5.0, 2.0])
    for row, output in zip(rows, (0.6, 0.4)):
        row["mechanism"] = {"output_rel": output}
    found = dt.coherence(_trajectory(rows))
    assert any(finding["check"] == "perfusion_follows_output_not_pressure" for finding in found["findings"] if finding["kind"] == dt.VIOLATION), found["findings"]


def test_b8_haemoglobin_is_a_concentration_red_cells_or_the_volume_moved():
    rows = _minutes("hb", [8.0, 9.0])
    for row in rows:
        row["state"] = {"blood": {"transfused_red_cells": 0.0}, "aux": {}, "V": 4000.0}
    found = dt.coherence(_trajectory(rows))
    assert any(finding["check"] == "haemoglobin_follows_red_cells_and_volume" for finding in found["findings"] if finding["kind"] == dt.VIOLATION), found["findings"]
    rows[1]["state"]["V"] = 3500.0                                       # the volume fell: the same red cells are more concentrated
    assert dt.coherence(_trajectory(rows))["violations"] == 0
    rows[1]["state"]["V"] = 4000.0
    rows[1]["state"]["blood"] = {"transfused_red_cells": 300.0}          # red cells were added: the rise is the transfusion's
    assert dt.coherence(_trajectory(rows, interventions=[{"minute": 1, "class": "blood", "order": "transfuse 1 unit"}]))["violations"] == 0


def test_b9_no_invariant_demands_one_clinical_presentation():
    """An invariant protects a RELATION, never a presentation: a low pressure with a clear sensorium and a normal
    pressure with a poor refill are both coherent, because neither breaks a mechanism."""
    awake = _minutes("sbp", [70.0, 68.0, 66.0])
    for row in awake:
        row["observables"]["consciousness"] = 0
        row["overlay"] = {"F": 0.0}
    assert dt.coherence(_trajectory(awake))["violations"] == 0
    cold = _minutes("sbp", [120.0, 122.0])
    for row, output in zip(cold, (0.5, 0.45)):
        row["observables"]["crt_s"] = 4.5
        row["mechanism"] = {"output_rel": output}
    assert dt.coherence(_trajectory(cold))["violations"] == 0


def test_b10_a_variable_the_authority_owns_reads_the_same_in_both_places():
    rows = _minutes("sbp", [90.0, 92.0])
    rows[1]["legacy"] = {"visible": {"sbp": 70}, "authoritative": True}
    found = dt.coherence(_trajectory(rows))
    assert any(finding["check"] == "one_source_for_each_variable" for finding in found["findings"] if finding["kind"] == dt.VIOLATION), found["findings"]


def test_b11_a_check_that_cannot_read_its_inputs_reports_a_limitation_and_never_loses_the_run():
    found = dt.coherence(_trajectory([{"minute": 1}]))
    assert found["violations"] == 0 and found["coherent"] is True
    assert all(finding["kind"] in (dt.LIMITATION, dt.DIVERGENCE) for finding in found["findings"]), found["findings"]


def test_b12_a_pulse_is_lost_only_where_the_rhythm_lost_it():
    rows = _minutes("sbp", [60.0, 40.0])
    rows[1]["observables"].update({"pulse_present": False, "rhythm": "sinus"})
    found = dt.coherence(_trajectory(rows))
    assert any(finding["check"] == "no_arrest_is_invented" for finding in found["findings"] if finding["kind"] == dt.VIOLATION), found["findings"]
    rows[1]["observables"]["rhythm"] = "asystole"                        # the rhythm lost it: nothing was invented
    assert dt.coherence(_trajectory(rows))["violations"] == 0


def test_b13_a_controlled_source_does_not_become_uncontrolled_again():
    rows = _minutes("sbp", [90.0, 90.0, 90.0])
    rows[0]["state"]["disease"] = {"gi_haemorrhage": {"controlled_at": None, "bleeding_fraction": 1.0}}
    rows[1]["state"]["disease"] = {"gi_haemorrhage": {"controlled_at": 2, "bleeding_fraction": 0.1}}
    rows[2]["state"]["disease"] = {"gi_haemorrhage": {"controlled_at": None, "bleeding_fraction": 1.0}}
    found = dt.coherence(_trajectory(rows))
    assert any(finding["check"] == "source_control_is_recorded" for finding in found["findings"] if finding["kind"] == dt.VIOLATION), found["findings"]
    rows[2]["state"]["disease"] = {"gi_haemorrhage": {"controlled_at": 2, "bleeding_fraction": 0.1}}
    assert dt.coherence(_trajectory(rows))["violations"] == 0


# -- C: what the adversarial review of this change found, kept from coming back -----------------------------------
def test_c1_the_documents_a_reader_uses_to_find_the_set_cite_the_digest_the_code_and_the_index_carry():
    """A document that cites a digest of an earlier generation sends a reader to a record that does not exist."""
    index = json.loads((ROOT / hr.INDEX_PATH).read_text(encoding="utf-8"))
    digest = index["records"][fgr.SET_PATH.name]["record_digest"]
    assert digest == fgr.PINNED_SET_DIGEST == STORED["record_digest"]
    for name in ("docs/PHASE3_GI_STAGE_3B_DECISIONS.md", "docs/COLA_DECISIONES_AI_ADVISOR.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        cited = {match for match in re.findall(r"\b[0-9a-f]{64}\b", text) if match in text.split(fgr.SET_ID)[-1][:4000] or fgr.SET_ID in text}
        assert digest in text, f"{name} does not cite the digest of the stage's own set"
        stale = [match for match in re.findall(r"`([0-9a-f]{64})`", text) if match == "a9b3bb3361bf8ec61598b2cb6601f1b11f29c9a976d07690739377a6c16857cc"]
        assert not stale, f"{name} still cites a digest of an earlier generation"
        assert cited is not None


def test_c2_the_limitation_about_findings_that_do_not_move_says_what_was_measured():
    """The reviewer-facing limitation is the one text that could bias Q7. It must agree with the measurement in the
    record, and the measurement is recomputed here from the stored series, not read from the summary."""
    flat: dict = {}
    for item in ITEMS.values():
        for key, points in item["series"].items():
            numbers = [point["value"] for point in points if isinstance(point["value"], (int, float))]
            if len(numbers) > 1 and max(numbers) - min(numbers) <= 1e-6:
                flat[key] = flat.get(key, 0) + 1
    assert flat.get("spo2") == len(ITEMS) and flat.get("respiratory_rate") == 10 and flat.get("lactate") == 10, flat
    assert flat.get("hr", 0) == 1 and "hb" not in flat and "crt_s" not in flat, flat
    text = dict(fgr.LIMITATIONS[2])["text"]
    assert "the saturation holds one value in every trajectory" in text
    assert "respiratory rate" in text and "lactate" in text
    assert "heart rate" not in text, "the heart rate moves in 19 of the 20 trajectories: the limitation must not say it never moves"


def test_c3_the_statement_of_the_record_names_both_cases():
    assert "two upper gastrointestinal bleeds" in fgr.STATEMENT and "one upper gastrointestinal bleed" not in fgr.STATEMENT
    assert set(builder.CASES) == set(fgr.CASES) and len(fgr.CASES) == 2


def test_c4_the_minutes_the_core_was_compared_against_the_engine_are_recorded_as_compared():
    """``ShadowMinute`` names that field ``compared_against_legacy``. Read under any other name it is silently False,
    and the record would state that no minute was ever compared."""
    result = paths.run_path("A", "gi_bleed_57m")
    trajectory = dt.trajectory(case_id="gi_bleed_57m", path_id="A", shadow=result["run"].enc.shadow,
                               overlay_rows=builder._overlay_rows(result["artifact"]), entries=result["run"].entries,
                               replay=builder.REPLAY, given=result["given"])
    compared = {int(row["minute"]) for row in trajectory["minutes"] if row.get("compared_with_the_engine")}
    assert compared, "no minute is recorded as compared against the engine"
    assert compared == set(trajectory["decision_points"]), (sorted(compared), trajectory["decision_points"])


def test_c5_a_second_disease_module_is_not_the_first_ones_source():
    """The record of control is PER module: a disease that was never controlled is not denounced with another's minute."""
    rows = _minutes("sbp", [90.0, 90.0, 90.0])
    rows[0]["state"]["disease"] = {"a_bleed": {"controlled_at": None}, "b_bleed": {"controlled_at": None}}
    rows[1]["state"]["disease"] = {"a_bleed": {"controlled_at": 2}, "b_bleed": {"controlled_at": None}}
    rows[2]["state"]["disease"] = {"a_bleed": {"controlled_at": 2}, "b_bleed": {"controlled_at": None}}
    assert dt.coherence(_trajectory(rows))["violations"] == 0, dt.coherence(_trajectory(rows))["findings"]
    rows[2]["state"]["disease"]["a_bleed"] = {"controlled_at": None}      # THAT one did become uncontrolled again
    found = dt.coherence(_trajectory(rows))
    assert [finding["check"] for finding in found["findings"] if finding["kind"] == dt.VIOLATION] == ["source_control_is_recorded"]
    assert "a_bleed" in found["findings"][0]["detail"] or any("a_bleed" in finding["detail"] for finding in found["findings"])


def test_c6_a_check_that_could_not_run_is_named_and_the_trajectory_is_not_called_coherent():
    """A reader that fails protected nothing, so it is named and the run is not reported coherent."""
    broken = dt.Check("broken_on_purpose", "nothing: it raises", lambda trajectory: (_ for _ in ()).throw(RuntimeError("probe")))
    original = dt.CHECKS
    try:
        dt.CHECKS = original + (broken,)
        found = dt.coherence(_trajectory(_minutes("sbp", [90.0, 90.0])))
    finally:
        dt.CHECKS = original
    assert found["checks_that_could_not_run"] == ["broken_on_purpose"] and found["coherent"] is False
    assert dt.coherence(_trajectory(_minutes("sbp", [90.0, 90.0])))["checks_that_could_not_run"] == []


def test_c7_no_stored_trajectory_had_a_check_that_could_not_run():
    assert STORED["audit"]["coherence_summary"]["checks_that_could_not_run"] == []
    for identifier, audit in AUDITS.items():
        assert audit["coherence"]["checks_that_could_not_run"] == [], identifier


def test_c8_a_set_that_lost_a_finding_is_not_this_package():
    """The guard that runs, not only the test: the loader itself refuses a set whose picture lost a finding."""
    stored = dict(STORED["items"][0])
    assert fgr.item_problems(stored) == [], fgr.item_problems(stored)
    stored["series"] = {key: value for key, value in stored["series"].items() if key != "hr"}
    problems = fgr.item_problems(stored)
    assert any("hr" in problem for problem in problems), problems


def test_c9_the_two_readings_of_consciousness_are_the_minutes_the_room_spoke():
    for identifier, item in ITEMS.items():
        minutes = [row["minute"] for row in item["consciousness"]]
        assert minutes == [row["minute"] for row in item["room"]], identifier
        assert all(row["room"] is not None for row in item["consciousness"]), identifier


def test_c10_the_review_modules_import_nothing_of_the_engine_the_authority_the_shadow_the_core_or_a_tool():
    """The page and its loader are reached from ``app.py``: whatever they import, the runtime imports. They must
    therefore import no engine, no authority, no shadow, no common core -- and no TOOL that reaches them, which is how
    the proposed category used to arrive and how the runtime came to reach the core outside its two declared
    crossings. The category now travels in the record, where the reviewer's own copy of it belongs.
    """
    banned = ("family_engine", "family_parser", "clinical_core", "runtime_authority", "runtime_shadow", "runtime_ne",
              "runtime_tone", "runtime_pressure", "pilot_acceptance", "order_pipeline", "development_trajectory")
    for name in ("faculty_gi_review.py", "faculty_gi_review_ui.py"):
        tree = ast.parse((ROOT / name).read_text(encoding="utf-8"))
        imports = {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
        imports |= {str(node.module) for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
        assert not any(item.startswith("test_") for item in imports), (name, sorted(imports))
        assert not any(item.split(".")[0].startswith(bad) for item in imports for bad in banned), (name, sorted(imports))
    # ...and the proposed category is in the record, one per scenario, each a word of the shared vocabulary.
    proposed = {entry["scenario_id"]: entry["category_proposed"] for entry in STORED["audit"]["scenarios"]}
    assert set(proposed) == set(fgr.SCENARIOS) and set(proposed.values()) <= set(fgr.CATEGORY_WORDS)
    assert LOADED["categories"] == {identifier: fgr.CATEGORY_WORDS[name] for identifier, name in proposed.items()}


# -- FD-E4-02: the decision package's numbers are the set's own, not prose ----------------------------------------
def test_e4_the_decision_package_quotes_the_numbers_the_set_itself_measured():
    """A package that asks for clinical decisions must quote measurements, and they must be the ones the certified
    set carries. If the set is regenerated and a count moves, this fails instead of the document drifting."""
    from pathlib import Path
    import faculty_gi_review as review
    package = (Path(__file__).resolve().parent / "docs" / "PHASE3_GI_E4_DECISION_PACKAGE.md").read_text(
        encoding="utf-8")
    summary = review.load_set()["audit"]["coherence_summary"]
    inert = {item["variable"]: item for item in summary["inert_common_variables"]}
    assert summary["violations"] == 0 and "0 violaciones" in package
    assert summary["trajectories"] == 20
    # saturation: inert in all of them; respiratory rate and lactate: in ten, the same five paths of both cases
    assert inert["spo2"]["trajectories"] == 20 and "**20 de 20**, inerte" in package
    assert inert["respiratory_rate"]["trajectories"] == 10 and "inerte en 10 de 20" in package
    assert sorted({item.split()[-1] for item in inert["respiratory_rate"]["held"]}) == ["A", "B", "D", "E", "J"]
    assert "`A, B, D, E, J` de **ambos** casos" in package
    # heart rate: inert in exactly one, and the package names it
    assert inert["hr"]["trajectories"] == 1 and inert["hr"]["held"] == ["gi_bleed_57m B"]
    assert "**19 de 20**" in package and "`gi_bleed_57m B`" in package
    # consciousness: the three examples of a level that moved with no mechanism behind it, by minute
    mechanism = next(row for row in summary["mechanism_divergences"]
                     if row["check"] == "consciousness_follows_a_mechanism")
    assert len(mechanism["examples"]) == 3 and "**3 trayectorias**" in package
    for example in mechanism["examples"]:
        assert f"min {example['minute']}" in package, example
    # and the six decisions are all there, grouped, with no isolated parameter asked for
    for decision in ("D1 ·", "D2 ·", "D3 ·", "D4 ·", "D5 ·", "D6 ·"):
        assert decision in package
    assert package.count("Lo que NO se pide") == 6


# -- D: a title never promises an order the encounter did not give ------------------------------------------------
#
# What this protects. The ten management paths are CONDITIONAL: a step is given at the first decision point where its
# condition holds. The paths were written against the 57-year-old man's pressures, so on the 72-year-old woman four of
# them ("Then norepinephrine", "Rate increased", "Weaned and stopped", "Stopped too early") never reach their
# vasopressor step at all: after volume and blood her pressure never falls to the plan's own hypotension reading at a
# decision point (90 mmHg systolic / 65 mmHg mean). The runner has always recorded that; until P3-564 the reviewer's
# item did not, so a reviewer answered seven questions about a vasopressor arc that never happened, on a course
# identical to another screen's. These tests keep that from coming back.
VASOPRESSOR = re.compile(r"norepinephrine|vasopressor", re.I)


def test_d1_a_scenario_whose_plan_named_a_vasopressor_either_gave_it_or_says_it_never_happened():
    promised = [sid for sid, item in ITEMS.items() if VASOPRESSOR.search(item["title"] + " " + item["purpose"] + " " + item["short"])]
    assert len(promised) >= 8, promised
    for sid in promised:
        item = ITEMS[sid]
        given = any(VASOPRESSOR.search(row["action"]) for row in item["timeline"])
        never = any(VASOPRESSOR.search(row["order"]) for row in item["not_reached"])
        assert given or never, f"{sid}: its title names a vasopressor, no turn gave one, and the item does not say it never happened"
        if not given:
            assert all(isinstance(row["why"], str) and "never" in row["why"] for row in item["not_reached"]), sid


def test_d2_the_four_trajectories_of_the_woman_that_never_reached_the_vasopressor_say_so_and_name_the_course_they_repeat():
    silent = {sid: item for sid, item in ITEMS.items() if not any(VASOPRESSOR.search(row["action"]) for row in item["timeline"])
              and VASOPRESSOR.search(item["title"])}
    assert sorted(silent) == ["3B-F-B", "3B-F-D", "3B-F-E", "3B-F-J"], sorted(silent)
    for sid, item in silent.items():
        assert item["not_reached"] and item["same_course_as"] == "3B-F-A", (sid, item["same_course_as"])
        first = item["not_reached"][0]
        assert "90 mmHg" in first["why"] and "65 mmHg" in first["why"] and "never given" in first["why"], first
    # the one they repeat does not claim to repeat anything, and it did give volume and blood
    assert ITEMS["3B-F-A"]["same_course_as"] is None and ITEMS["3B-F-A"]["not_reached"] == []


def test_d3_every_repeated_course_is_named_as_such_and_no_distinct_course_claims_to_repeat_one():
    key = {sid: builder._course_key(item) for sid, item in ITEMS.items()}
    first_of: dict = {}
    for sid in ITEMS:                                                   # the order of the set is the order of review
        first_of.setdefault(key[sid], sid)
    for sid, item in ITEMS.items():
        expected = None if first_of[key[sid]] == sid else first_of[key[sid]]
        assert item["same_course_as"] == expected, (sid, item["same_course_as"], expected)
        if item["same_course_as"]:
            assert key[sid] == key[item["same_course_as"]], sid
    # the twenty screens cover seventeen distinct recorded courses: the four above, and no others, repeat one
    assert len({value for value in key.values()}) == 16
    assert sorted(sid for sid, item in ITEMS.items() if item["same_course_as"]) == ["3B-F-B", "3B-F-D", "3B-F-E", "3B-F-J"]


def test_d4_the_screen_shows_what_never_happened_with_the_actions_and_before_the_lock():
    source = (ROOT / "faculty_gi_review_ui.py").read_text(encoding="utf-8")
    body = source.split("def _scenario(")[1].split("\ndef ")[0]
    assert "_plan_block(st, view)" in body
    # with the actions, and before the first impression is locked: both orderings matter
    assert body.index("_timeline_table(st, view)") < body.index("_plan_block(st, view)") < body.index('if not state["locked"]')
    assert body.index("_plan_block(st, view)") < body.index('"**Technical differences**')
    # and the view the reviewer gets carries them: there is no other view
    view = fgr.blind_view(ITEMS["3B-F-B"])
    assert view["not_reached"] == ITEMS["3B-F-B"]["not_reached"] and view["same_course_as"] == "3B-F-A"


def test_d5_a_malformed_or_dishonest_plan_block_is_a_problem_not_an_exception():
    stored = {item["scenario_id"]: item for item in STORED["items"]}       # the item as the record carries it: the loader adds a reviewer's questions
    good = stored["3B-F-B"]
    assert fgr.item_problems(good) == []
    assert fgr.item_problems(dict(good, not_reached=[{"n": 1, "order": "x"}]))                   # missing a key
    assert fgr.item_problems(dict(good, not_reached=[{"n": 2, "order": "x", "why": "y"}]))       # not numbered in order
    assert fgr.item_problems(dict(good, not_reached=[{"n": 1, "order": "x", "why": ""}]))        # a step with no reason
    assert fgr.item_problems(dict(good, same_course_as="3B-F-B"))                                # itself
    ran = good["timeline"][0]["action"]                                                          # a turn the encounter DID run
    assert fgr.item_problems(dict(good, not_reached=[{"n": 1, "order": ran, "why": "it never happened"}]))
    assert fgr.item_problems(dict(good, same_course_as="NOT-A-SCENARIO"))
    # and an item that simply gave every step of its plan is not a problem
    assert fgr.item_problems(stored["3B-M-B"]) == []
