"""The ordinary page hands its actual settled bundle to one core transaction."""
from copy import deepcopy
import pytest

from laboratory_route import ordinary
from laboratory_route.collection import CollectionRefused
from laboratory_route import successor
from family_parser import parse_family_actions
from test_doses_by_solution_and_by_weight import start, submit, widget
import pilot_acceptance



@pytest.fixture(autouse=True)
def gi_ordinary_preview_fixture(request, monkeypatch):
    """Local to GI test modules; the application must still reject preview."""
    import runtime_shadow_evidence as evidence
    if request.node.get_closest_marker("real_core_lineage") is not None:
        return
    # Merely setting the environment flag is not a substitute for the
    # explicit certification plugin. Its patched reader has a real reader.
    if getattr(evidence.successor_status, "real", None) is None:
        return
    verdict = evidence.core_lineage_verdict()
    if verdict["ok"] and verdict["active_core"] == "PHASE2_AMENDMENT_9":
        monkeypatch.setattr(pilot_acceptance, "gi_development_lineage", evidence.core_lineage_verdict)


def setup(monkeypatch):
    import candidate_lab
    for flag in (*candidate_lab.AUTHORITY_FLAGS, *candidate_lab.PILOT_FLAGS,
                 *candidate_lab.OTHER_ENVIRONMENTS, candidate_lab.CERTIFICATION_PREVIEW_FLAG,
                 candidate_lab.FLAG, candidate_lab.SHADOW_FLAG):
        monkeypatch.delenv(flag, raising=False)
    monkeypatch.setenv("MRS_OFFLINE_CASES", "1")
    monkeypatch.setenv(ordinary.FLAG, "on")


def test_raw_bundle_and_activity_never_call_old_minute(monkeypatch):
    setup(monkeypatch)
    state = pilot_acceptance.Encounter("gi_bleed_57m").state
    live = {}
    config = {"account": True, "generation": "actual-attempt"}
    def old(*args, **kwargs):
        raise AssertionError("the legacy minute/surface ran")
    monkeypatch.setattr(successor, "_minute", old)
    monkeypatch.setattr(successor, "_surface", old)
    parsed = parse_family_actions("Send an arterial blood gas. Reassess in 1 minute.")
    result = ordinary.execute(state, live, parsed, parsed["actions"], **config)
    assert result["executed"] and state[ordinary.MARK]["generation"] == "actual-attempt"
    assert ordinary.SESSION in live
    assert result["common_core_development"]["minute_receipts"]
    assert "abg" not in state["diagnostics"]
    activity = ordinary.activity(state, live, "Examination", 10, **config)
    assert activity["elapsed_min"] == 10 and "abg" in state["diagnostics"]
    assert activity["common_core_development"]["surface"]
    surface = activity["common_core_development"]["surface"][-1]["fields"]
    assert "tissue_perfusion" not in state["hidden"]
    assert "oxygen_delivery" not in state["hidden"]
    assert state["hidden"]["core_oxygen_delivery_relative_to_arrival"] == surface["delivery_rel"]
    assert state["hidden"]["core_output_relative_to_arrival"] == surface["output_rel"]
    assert "pulmonary_congestion" not in state["hidden"]
    assert state["hidden"]["core_lung_water_coordinate"] == surface["overload_coordinates"]["lung_water"]
    assert state["hidden"]["core_gas_exchange_impairment"] == surface["overload_coordinates"]["gas_exchange_impairment"]
    assert state["observable"] == live[ordinary.SESSION].state["observable"]
    before = deepcopy(state)
    monkeypatch.delenv(ordinary.FLAG)
    assert ordinary.requested(state)
    with pytest.raises(CollectionRefused, match="CONFIGURATION_REFUSED"):
        ordinary.activity(state, live, "Examination", 1, **config)
    assert state == before
    monkeypatch.setenv(ordinary.FLAG, "on")
    # An old attempt without provenance remains closed. The new checkpoint
    # can be replayed from JSON into a completely empty session.
    legacy_saved = deepcopy(state)
    legacy_saved.pop(ordinary.CHECKPOINT)
    with pytest.raises(CollectionRefused, match="CANNOT_REOPEN"):
        ordinary.activity(legacy_saved, {}, "Examination", 1, **config)
    old_version = deepcopy(state)
    old_version[ordinary.CHECKPOINT]["version"] = "GI_RECEIPT_REPLAY_V3"
    with pytest.raises(CollectionRefused, match="CANNOT_REOPEN"):
        ordinary.activity(old_version, {}, "Examination", 1, **config)
    import json
    restored = json.loads(json.dumps(state))
    restarted = {}
    ordinary.activity(restored, restarted, "Examination", 1, **config)
    ordinary.activity(state, live, "Examination", 1, **config)
    assert ordinary._regions(restored) == ordinary._regions(state)
    assert restarted[ordinary.SESSION].specimens == live[ordinary.SESSION].specimens
    corrupted = deepcopy(restored)
    corrupted[ordinary.CHECKPOINT]["turns"][0]["proof"]["minute"] += 1
    with pytest.raises(CollectionRefused, match="REPLAY_RECEIPT_MISMATCH"):
        ordinary.activity(corrupted, {}, "Examination", 1, **config)


def test_ordinary_actual_resident_page(monkeypatch, tmp_path):
    setup(monkeypatch)
    app = start(tmp_path, monkeypatch, "gi_bleed_57m", "R2-05")
    assert not app.exception
    assert app.session_state["_attempt_id"]
    def old(*args, **kwargs):
        raise AssertionError("ordinary page called retired legacy physiology")
    monkeypatch.setattr(successor, "_minute", old)
    monkeypatch.setattr(successor, "_surface", old)
    import family_engine
    monkeypatch.setattr(family_engine, "_minute", old)
    monkeypatch.setattr(family_engine, "_surface", old)
    submit(app, "Send an arterial blood gas. Reassess in 10 minutes.")
    assert not app.exception
    state = app.session_state["state"]
    assert state.get(ordinary.MARK), [w.value for w in app.warning]
    assert "abg" in state["diagnostics"]
    # The ordinary page, not just a headless collector, now acquires both
    # sample types. The actual result is a named candidate and not PaCO2.
    submit(app, "Send a venous blood gas. Reassess in 10 minutes.")
    assert not app.exception
    state = app.session_state["state"]
    result = state["diagnostics"]["vbg"]
    assert result["pco2_mm_hg"] > 0 and result["base_excess_mmol_l"] is None
    assert "Experimental venous transport approximation" in result["report"]
    trace = app.session_state["management_trace"]
    assert trace[-1]["common_core_development_v1"]["surface"]
    assert "common_core_development_v1" in trace[-1]["trace_extensions"]
    widget(app.radio, "Encounter").set_value("Examine").run()
    widget(app.selectbox, "Examine").set_value("General appearance").run()
    widget(app.button, "Examine patient").click().run()
    assert not app.exception
    assert app.session_state["management_trace"][-1]["common_core_development_v1"]["surface"]
    # Treatment must traverse the normal learner reasoning gate and the
    # common-core transaction, not a direct headless test shortcut.
    submit(app, "My working model is that reduced preload contributes to poor perfusion. "
                "My priority is to improve perfusion. Give 500 mL normal saline IV. "
                "I expect improved blood pressure and capillary refill. Reassess blood pressure, heart rate, mental status, and perfusion in 5 minutes.")
    assert not app.exception
    trace = app.session_state["management_trace"]
    assert trace[-1]["execution_status"] == "executed", (trace[-1], [w.value for w in app.warning])
    assert trace[-1]["common_core_development_v1"]["minute_receipts"]
    assert app.session_state["state"]["treatments"]["total_crystalloid_ml"] > 0
    order_ids = {o.get("order_id", o.get("id")) for o in trace[-1]["orders"]}
    mirrors = app.session_state[ordinary.SESSION].shadow.mirrored
    assert any(m.kind == "fluid" and m.ledger_order_id in order_ids for m in mirrors)
    # Verify the real persistence route, not just a Python object in the page.
    from account_store import AccountStore
    store = AccountStore(f"sqlite:///{tmp_path / 'accounts.sqlite3'}", allow_sqlite=True)
    saved = store.get_attempt(app.session_state["_account_token"], app.session_state["_attempt_id"])
    assert saved["payload"]["session"]["state"][ordinary.MARK] == app.session_state["state"][ordinary.MARK]
    assert saved["payload"]["session"]["management_trace"][-1]["common_core_development_v1"]["arrival_model"] == (
        trace[-1]["common_core_development_v1"]["arrival_model"])
    # A cold process can restore the serialized database attempt and advance
    # without re-running the original clinical decision through a parser.
    durable = deepcopy(saved["payload"]["session"]["state"])
    cold = {}
    config = {"account": True, "generation": app.session_state["_attempt_id"]}
    restored = ordinary.route(durable, cold, **config)
    assert restored.shadow.digests() == app.session_state[ordinary.SESSION].shadow.digests()
    assert restored.specimens == app.session_state[ordinary.SESSION].specimens
    assert ordinary.activity(durable, cold, "Examination", 1, **config)["elapsed_min"] == 1
    assert durable["sim_time"] == state["sim_time"] + 1
    submit(app, "Measure temperature. Reassess in 1 minute.")
    assert not app.exception
    reading = app.session_state["state"]["diagnostics"]["temperature"]
    assert reading["temperature_c"] is None
    assert "not modeled" in reading["report"]
    assert app.session_state["management_trace"][-1]["common_core_development_v1"]["frozen_scope"]["denominator"] == 24


def test_ordinary_resident_crosses_source_control_boundary(monkeypatch, tmp_path):
    """R4 on the actual learner page, not a faculty route or a synthetic timeline."""
    setup(monkeypatch)
    app = start(tmp_path, monkeypatch, "gi_bleed_72f", "R2-05")
    import family_engine
    def old(*args, **kwargs):
        raise AssertionError("ordinary source control used retired legacy physiology")
    for module in (successor, family_engine):
        monkeypatch.setattr(module, "_minute", old)
        monkeypatch.setattr(module, "_surface", old)
    commands = [
        "My working model is that reduced circulating volume from GI bleeding contributes to poor perfusion. "
        "My priority is to improve perfusion. Give 1 litre of normal saline over 15 minutes. "
        "Transfuse 2 units of packed red cells. I expect improved blood pressure and capillary refill. "
        "Reassess blood pressure, heart rate, mental status and perfusion in 15 minutes.",
        "My working model is that ongoing bleeding drives shock. My priority is control of the bleeding. "
        "Consult gastroenterology for urgent endoscopy. I expect bleeding to stop and perfusion to improve. "
        "Reassess blood pressure and perfusion in 15 minutes.",
        "Reassess blood pressure and perfusion in 30 minutes.",
        "Send a hemoglobin and lactate. Reassess in 15 minutes.",
    ]
    for command in commands:
        submit(app, command)
        assert not app.exception
        last = app.session_state["management_trace"][-1]
        assert last.get("common_core_development_v1", {}).get("status") == ordinary.VERSION, (
            last.get("execution_status"), last.get("clarification"), [w.value for w in app.warning])
    state = app.session_state["state"]
    assert state["family_state"]["endoscopy_at"] is not None
    for _ in range(8):
        current = app.session_state["state"]["sim_time"]
        if current >= 240:
            break
        submit(app, f"Reassess blood pressure and perfusion in {min(30,240-current)} minutes.")
        assert not app.exception
        assert app.session_state["state"]["sim_time"] > current
    assert app.session_state["state"]["sim_time"] == 240
    trace = app.session_state["management_trace"]
    assert any(e.get("common_core_development_v1", {}).get("source_control") for e in trace)
    # R4 includes the actual application's close and review transition,
    # not just reaching the time horizon in a simulated course.
    widget(app.button, "Complete Encounter & Begin Review").click().run()
    assert not app.exception
    if not app.session_state["encounter_ended"]:
        widget(app.button, "Finish now").click().run()
    assert not app.exception
    assert app.session_state["encounter_ended"]
    frozen = app.session_state["encounter_closed_trace"]
    assert any(e.get("common_core_development_v1", {}).get("source_control") for e in frozen)


def test_oxygen_plateau_is_honest_on_the_resident_page_and_in_review(monkeypatch, tmp_path):
    setup(monkeypatch)
    app = start(tmp_path, monkeypatch, "gi_bleed_57m", "R2-05")
    submit(app, "My working model is that bleeding reduces oxygen delivery. "
                "My priority is to support oxygenation. Give oxygen by non-rebreather at 15 L/min. "
                "I expect oxygen saturation to rise. Reassess oxygen saturation and breathing in 5 minutes.")
    assert not app.exception
    assert app.session_state["management_trace"][-1]["execution_status"] == "executed"
    submit(app, "Send an arterial blood gas. Reassess in 10 minutes.")
    assert not app.exception
    state = app.session_state["state"]
    abg = state["diagnostics"]["abg"]
    assert abg["pao2_mm_hg"] is None and abg["pf_ratio"] is None
    # The same recorded panel must survive the two actual review formatters.
    import ast
    from pathlib import Path
    funcs = [n for n in ast.parse(Path("app.py").read_text()).body
             if isinstance(n, ast.FunctionDef) and n.name in {"_trace_state_text", "_trace_state_words"}]
    namespace = {}
    exec(compile(ast.Module(body=funcs, type_ignores=[]), "app.py", "exec"), namespace)
    snapshot = {"diagnostics": {"abg": abg}}
    render = namespace["_trace_state_text"]
    assert "PaO₂ not identifiable, P/F not identifiable" in render(snapshot)
    assert "PaO₂ no identificable, P/F no identificable" in render(snapshot, "es")
    finite = deepcopy(snapshot)
    finite["diagnostics"]["abg"].update(pao2_mm_hg=91, pf_ratio=433)
    for language in ("en", "es"):
        assert "PaO₂ 91 mmHg, P/F 433" in render(finite, language)


def test_ordinary_reduced_reserve_case_exposes_core_congestion(monkeypatch, tmp_path):
    setup(monkeypatch)
    monkeypatch.setenv(ordinary.CONGESTION_FLAG, "LOW_RESERVE_EARLY_KNEE")
    app = start(tmp_path, monkeypatch, "gi_bleed_72f", "R2-05")
    import family_engine
    from laboratory_route import minute_hb, surface
    def old(*args, **kwargs):
        raise AssertionError("retired minute, surface or transfusion rule")
    for module in (successor, family_engine):
        monkeypatch.setattr(module, "_minute", old)
        monkeypatch.setattr(module, "_surface", old)
    for module in (minute_hb, surface):
        monkeypatch.setattr(module, "transfusion_overload", old)
    commands = [
        "My working model is that reduced circulating volume from GI bleeding contributes to poor perfusion. "
        "My priority is to improve perfusion. Give 1 litre of normal saline over 15 minutes. "
        "Transfuse 2 units of packed red cells. I expect improved blood pressure and capillary refill. "
        "Reassess blood pressure, heart rate, mental status and perfusion in 15 minutes.",
        "My working model is that ongoing bleeding drives shock. My priority is control of the bleeding. "
        "Consult gastroenterology for urgent endoscopy. I expect bleeding to stop and perfusion to improve. "
        "Reassess blood pressure and perfusion in 15 minutes.",
        "Reassess blood pressure and perfusion in 30 minutes.",
        "Send a hemoglobin and lactate. Reassess in 15 minutes.",
    ]
    # Explicitly excessive synthetic stress test, NOT treatment advice.
    commands.extend(["My working model is unresolved anemia. My priority is blood delivery. "
                     "Transfuse 4 units of packed red cells over 15 minutes. "
                     "I expect hemoglobin to rise. Reassess blood pressure, breathing and oxygen saturation in 15 minutes."] * 2)
    commands += ["Reassess blood pressure and oxygen saturation in 15 minutes.",
                 "Send an arterial blood gas. Reassess in 10 minutes."]
    for command in commands:
        submit(app, command)
        assert not app.exception
        last = app.session_state["management_trace"][-1]
        assert last.get("common_core_development_v1", {}).get("status") == ordinary.VERSION, (
            last.get("execution_status"), [w.value for w in app.warning])
    state = app.session_state["state"]
    coordinates = state["family_state"]["common_core_congestion"]
    assert coordinates["lung_water"] > 0 and coordinates["gas_exchange_impairment"] > 0
    assert state["observable"]["spo2"] < 96
    assert not state["family_state"].get("transfusion_overload_units")
    assert "not determined" in ordinary.examination_finding(state, "Respiratory")
    trace = app.session_state["management_trace"]
    assert trace[-1]["common_core_development_v1"]["surface"][-1]["fields"]["overload_coordinates"] == coordinates
