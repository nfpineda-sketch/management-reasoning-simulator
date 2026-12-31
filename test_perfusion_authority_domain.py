"""FD-P10-01/02/05: el dominio de autoridad parametrizado (`TD-652`), la re-aserción y el aislamiento, y la lista
medida de lo que falta.

LAS TRES AFIRMACIONES QUE ESTA PÁGINA DEFIENDE

1. **La compuerta admite hoy un dominio que no es la presión, y admitirlo no activa nada.** Cada control negativo se
   ejercita **de uno en uno**, con su control positivo al lado, y con el dominio de perfusión admitido la compuerta
   **sigue negándose**, nombrando qué condición falla.
2. **El camino de la presión no se movió.** La comprobación de contención nueva es **equivalente** a la regla literal
   que sustituye, sobre una batería de estados, y la re-aserción de la presión escribe exactamente lo que escribía.
3. **La re-aserción y el aislamiento corren dentro de la transacción del turno**, y el aislamiento **sólo puede
   restaurar**: lo que pone es un paso de la aritmética del propio motor heredado, y si no puede calcularlo la
   escritura **aborta** en vez de dejar un estado a medio aislar.

LO QUE NO SE HACE AQUÍ, y es el punto: la concesión del relleno **no se activa**. El adaptador real se niega siempre.
Para ejercitar el camino de escritura se registra un adaptador **TEST-ONLY**, exactamente como `test_runtime_authority`
registra una aprobación TEST-ONLY: existe dentro de una sesión de pruebas, no es una decisión docente y no aprueba
nada.
"""
import ast
import inspect
import tempfile
from copy import deepcopy
from pathlib import Path

import pytest

import family_engine
import perfusion_authority.adapter as adapter
import perfusion_view.grant as grant
import perfusion_authority.requirements as requirements
import runtime_authority as ra
import runtime_authority_store as store
import runtime_shadow as rs

ROOT = Path(__file__).resolve().parent
CASE = "gi_bleed_57m"
PRESSURE = ra.AUTHORITY_DOMAIN
PERFUSION = grant.DOMAIN
DIGEST = "d" * 64
TEST_ONLY_ID = "test_only_perfusion_point"
TEST_ONLY_SNAPSHOT = {"id": TEST_ONLY_ID, "approved_by_faculty": True,
                      "decision": "TEST ONLY: exists inside one test session, approves nothing",
                      "runtime_parameter_snapshot_id": rs.PARAMETER_SNAPSHOT_ID,
                      "parameters": {"test_only_placeholder": 1.0}}
STORE_DIR = tempfile.mkdtemp(prefix="phase10-perfusion-domain-")


class _TestOnlyAdapter:
    """Un adaptador TEST-ONLY: el adaptador real con su concesión sustituida por un permiso de prueba.

    No es una decisión docente, no aprueba ninguna magnitud y no existe fuera de esta sesión de pruebas. Es la única
    manera de ejercitar el camino de escritura de un dominio cuya concesión está **preparada y no activa**, igual que
    `TEST_ONLY_SNAPSHOT` es la única manera de ejercitar un commit sin una instantánea docente.
    """

    DOMAIN_ID = adapter.DOMAIN_ID
    GRANT_ID = adapter.GRANT_ID

    @staticmethod
    def grant_permits(**run):
        return True, []

    @staticmethod
    def complete_write(prepared, **kwargs):
        return adapter.complete_write(prepared, **kwargs)

    @staticmethod
    def restoration_problems(written, **kwargs):
        return adapter.restoration_problems(written, **kwargs)


@pytest.fixture(autouse=True)
def _pinned_store(monkeypatch):
    monkeypatch.setenv(store.STORE_FLAG, STORE_DIR)


@pytest.fixture(autouse=True)
def _no_adapter_leaks():
    """Ninguna prueba deja un adaptador registrado para la siguiente. La ranura vuelve vacía siempre."""
    ra.clear_domain_adapters()
    yield
    ra.clear_domain_adapters()


@pytest.fixture(scope="module")
def gi_state():
    import pilot_acceptance
    state = deepcopy(pilot_acceptance.Encounter(CASE).state)
    family_engine.advance_clinical_time(state, 1)
    return state


@pytest.fixture
def configured(monkeypatch):
    """La configuración más favorable que una corrida podría producir, con una aprobación TEST-ONLY."""
    monkeypatch.setitem(ra._APPROVED_SNAPSHOT_POINTS, TEST_ONLY_ID, TEST_ONLY_SNAPSHOT)
    for name, value in ((ra.AUTHORITY_FLAG, ra.MODE_LIMITED_COMMON_AUTHORITY),
                        (ra.SNAPSHOT_FLAG, TEST_ONLY_ID), (ra.ENVIRONMENT_FLAG, "development")):
        monkeypatch.setenv(name, value)
    for name in ra.PILOT_FLAGS + ra.PILOT_REQUIRED_ON:
        monkeypatch.delenv(name, raising=False)
    return TEST_ONLY_SNAPSHOT


def _needs_a_certified_lineage():
    """Salta ESTA prueba si la compuerta de linaje rechaza el núcleo activo. Por prueba, no por archivo: las otras
    43 de esta página miden el registro, la contención y la lectura sin tocar la autoridad, y deben correr siempre."""
    import runtime_shadow_evidence as lineage
    if not lineage.core_lineage_ok():
        verdict = lineage.core_lineage_verdict()
        pytest.skip(f"the lineage gate refuses the active core ({verdict['active_core']}: {verdict['status']}), "
                    "the declared state of an amendment under certification: run the certification preview plugin")


def _environ():
    return {ra.AUTHORITY_FLAG: ra.MODE_LIMITED_COMMON_AUTHORITY, ra.SNAPSHOT_FLAG: TEST_ONLY_ID,
            ra.ENVIRONMENT_FLAG: "development"}


# == A · el registro de dominios: el control positivo y cada negativo de uno en uno ===============================
def test_a1_the_registry_declares_two_domains_and_the_pressure_one_is_still_the_default():
    assert ra.AUTHORITY_DOMAIN == ("sbp", "dbp", "map")
    assert sorted(ra.AUTHORITY_DOMAINS) == ["perfusion", "pressure"]
    assert ra.AUTHORITY_DOMAINS["pressure"].fields == ra.AUTHORITY_DOMAIN
    assert ra.AUTHORITY_DOMAINS["pressure"].live is True
    assert ra.AUTHORITY_DOMAINS["perfusion"].fields == PERFUSION == ("crt",)
    assert ra.AUTHORITY_DOMAINS["perfusion"].live is False
    assert ra.AUTHORITY_DOMAINS["perfusion"].grant_id == grant.LIVE_GRANT_ID
    assert ra.AUTHORITY_DOMAINS["perfusion"].grant_module_is_routed is False
    # La firma por omisión de cada función pública del dominio sigue siendo la presión.
    for function in (ra.ownership, ra.domain_is_coherent, ra.admissible_domain, ra.registered_domain):
        assert inspect.signature(function).parameters["domain"].default == ra.AUTHORITY_DOMAIN, function


def test_a2_the_positive_control_both_registered_domains_are_admissible():
    for domain in (PRESSURE, PERFUSION):
        ok, why = ra.admissible_domain(domain)
        assert ok and why == "", (domain, why)


@pytest.mark.parametrize("domain,refusal", [
    (("sbp",), ra.DOMAIN_NOT_REGISTERED),
    (("sbp", "dbp"), ra.DOMAIN_NOT_REGISTERED),
    (("hr",), ra.DOMAIN_NOT_REGISTERED),
    (("crt", "hr"), ra.DOMAIN_NOT_REGISTERED),
    ((), ra.DOMAIN_IS_EMPTY),
    (("crt", "extremities"), ra.DERIVED_LABELS_ARE_NOT_OWNED),
    (("crt", "peripheral_perfusion"), ra.DERIVED_LABELS_ARE_NOT_OWNED),
    (("sbp", "dbp", "map", "crt"), ra.DOMAIN_MIXES_TWO_DOMAINS),
])
def test_a3_each_inadmissible_domain_is_refused_on_its_own_and_by_name(domain, refusal):
    """De uno en uno: se pide EXACTAMENTE un dominio mal formado y se comprueba que aparece SU negativa."""
    ok, why = ra.admissible_domain(domain)
    assert not ok and why.startswith(refusal), (domain, why)
    # ...y el control positivo con el mismo código: los dos registrados siguen admitidos.
    assert ra.admissible_domain(PRESSURE)[0] and ra.admissible_domain(PERFUSION)[0]


def test_a4_the_ownership_contract_of_the_perfusion_domain_owns_the_number_and_derives_the_words():
    owners = ra.ownership(PERFUSION)
    assert owners["crt"] == ra.COMMON
    for label in ra.PERFUSION_DERIVED_LABELS:
        assert owners[label] == ra.DERIVED_IN_DISPLAY, label
    # El contrato de la presión no se movió: `map` sigue siendo del display y las otras siguen heredadas.
    pressure = ra.ownership(PRESSURE)
    assert pressure["map"] == ra.DERIVED_IN_DISPLAY
    assert sorted(name for name, owner in pressure.items() if owner == ra.COMMON) == ["dbp", "sbp"]
    assert "crt_s" in pressure and pressure["crt_s"] in (ra.LEGACY, ra.COMPARISON_ONLY)


# == B · la compuerta: admite el dominio y sigue negándose ========================================================
def test_b1_the_gate_now_admits_the_perfusion_domain_and_still_refuses(gi_state, configured):
    decision = ra.gate(gi_state, environ=_environ(), unsupported=(), domain=PERFUSION)
    assert decision.conditions["authority_domain"] is True, "TD-652: la compuerta admite el dominio"
    assert not decision.granted, "admitir un dominio no es autorizarlo"
    failing = sorted(name for name, ok in decision.conditions.items() if not ok)
    assert "explicit_development_grant" in failing, failing
    assert any(ra.NO_ADAPTER_REGISTERED in reason for reason in decision.reasons), decision.reasons
    assert any(ra.NO_GRANT_MODULE_ROUTED in reason for reason in decision.reasons), decision.reasons


def test_b2_the_gate_still_evaluates_ten_conditions_and_the_pressure_run_is_unchanged(gi_state):
    for domain in (PRESSURE, PERFUSION, None):
        decision = (ra.gate(gi_state, environ={}, unsupported=()) if domain is None
                    else ra.gate(gi_state, environ={}, unsupported=(), domain=domain))
        assert set(decision.conditions) == set(ra.GATE_CONDITIONS) and len(decision.conditions) == 10
        assert not decision.granted, domain


def test_b3_an_inadmissible_domain_fails_the_gate_condition_with_its_own_reason(gi_state):
    decision = ra.gate(gi_state, environ={}, unsupported=(), domain=("crt", "extremities"))
    assert decision.conditions["authority_domain"] is False
    assert any(ra.DERIVED_LABELS_ARE_NOT_OWNED in reason for reason in decision.reasons), decision.reasons


def test_b4_with_the_real_adapter_registered_the_gate_still_refuses_and_says_which_condition(gi_state, configured):
    _needs_a_certified_lineage()
    ra.register_domain_adapter(adapter.DOMAIN_ID, adapter)
    decision = ra.gate(gi_state, environ=_environ(), unsupported=(), domain=PERFUSION)
    assert decision.conditions["authority_domain"] is True
    assert decision.conditions["explicit_development_grant"] is False
    assert not decision.granted
    # La negativa es la de la CONCESIÓN de este dominio, no la de la presión ni la de la norepinefrina: el
    # `silent_fallback_to_the_pressure_grant` que la propia concesión declara como prohibido.
    grant_reason = next(reason for reason in decision.reasons
                        if "NO_EXPLICIT_DEVELOPMENT_GRANT_FOR_THIS_RUN" in reason)
    assert "PERFUSION_GRANT" in grant_reason, grant_reason
    assert "PRESSURE" not in grant_reason and "NOREPINEPHRINE" not in grant_reason, grant_reason


def test_b5_a_tone_selector_or_a_historical_reconstruction_never_opens_this_domain(gi_state, configured,
                                                                                   monkeypatch):
    _needs_a_certified_lineage()
    ra.register_domain_adapter(adapter.DOMAIN_ID, _TestOnlyAdapter)
    import runtime_tone_snapshot as tone
    monkeypatch.setenv(ra.TONE_FLAG, tone.SNAPSHOT_ID)
    decision = ra.gate(gi_state, environ={**_environ(), ra.TONE_FLAG: tone.SNAPSHOT_ID},
                       unsupported=(), domain=PERFUSION)
    assert decision.conditions["explicit_development_grant"] is False and not decision.granted
    assert any("tone selector" in reason for reason in decision.reasons), decision.reasons


# == C · el camino de la presión no se movió =====================================================================
#: Una batería de pares (antes, después) que cubre lo que la regla literal cubría: dentro del dominio, fuera de él,
#: fuera del observable, y los dos casos que el propio módulo declara (identidad canónica y NaN).
def _battery():
    base = {"sim_time": 10, "observable": {"sbp": 90, "dbp": 55, "map": 67, "hr": 110, "crt": 5.0},
            "family_state": {"perfusion_recovered_min": 3}, "hidden": {"tissue_perfusion": 0.6}}
    pairs = [(base, base)]
    for key, value in (("sbp", 92), ("dbp", 56), ("map", 68), ("hr", 115), ("crt", 4.0)):
        pairs.append((base, {**base, "observable": {**base["observable"], key: value}}))
    pairs.append((base, {**base, "family_state": {"perfusion_recovered_min": 4}}))
    pairs.append((base, {**base, "hidden": {"tissue_perfusion": 0.7}}))
    pairs.append((base, {**base, "sim_time": 11}))
    pairs.append((base, {**base, "observable": {**base["observable"], "spo2": 97}}))
    pairs.append((base, {**base, "observable": {**base["observable"], "sbp": float("nan")}}))
    return pairs


def test_c1_the_new_containment_check_is_equivalent_to_the_literal_rule_it_replaces():
    """La regla literal era ``self._moved(after, prepared) <= {"sbp", "dbp", "map"}``. La nueva lee el registro.

    Sobre la batería entera las dos dan **el mismo veredicto**, par por par: no es una comprobación más laxa ni más
    estricta para la presión, es la misma dicha con datos.
    """
    for before, after in _battery():
        literal = ra.AuthoritySite._moved(before, after) <= {"sbp", "dbp", "map"}
        measured = not ra.write_containment_problems(before, after, PRESSURE)
        assert literal == measured, (before, after, ra.write_containment_problems(before, after, PRESSURE))


def test_c2_the_perfusion_domain_allows_exactly_its_own_fields_and_its_two_protected_keys():
    base, = [pair[0] for pair in _battery()[:1]]
    for key, value, allowed in (("crt", 4.0, True), ("peripheral_perfusion", "impaired", True),
                                ("extremities", "Cold", True), ("sbp", 92, False), ("hr", 115, False)):
        after = {**base, "observable": {**base["observable"], key: value}}
        problems = ra.write_containment_problems(base, after, PERFUSION)
        assert (not problems) is allowed, (key, problems)
    assert not ra.write_containment_problems(base, {**base, "hidden": {"tissue_perfusion": 0.7}}, PERFUSION)
    assert not ra.write_containment_problems(
        base, {**base, "family_state": {"perfusion_recovered_min": 4}}, PERFUSION)
    # ...y una clave de primer nivel que no es ninguna de las dos sigue siendo una escritura fuera del dominio.
    assert ra.write_containment_problems(base, {**base, "treatments": {"blood": 1}}, PERFUSION)
    # ...igual que un campo no declarado DENTRO de una clave protegida.
    assert ra.write_containment_problems(base, {**base, "hidden": {**base["hidden"], "effective_map": 9}},
                                         PERFUSION)


def test_c3_the_pressure_reassertion_writes_exactly_what_it_wrote_and_names_no_literal_domain():
    source = inspect.getsource(ra.AuthoritySite._reassertion)
    assert 'domain_point(dict(after).get("observable"), self.domain)' in source
    assert '<= {"sbp", "dbp", "map"}' not in source, "la contención literal se sustituyó por el registro"
    assert 'observable.update({"sbp": written["sbp"], "dbp": written["dbp"]})' in source
    assert "derived_map(written.get(\"sbp\"), written.get(\"dbp\"))" in source
    assert ra.pressure_point({"sbp": 90, "dbp": 55.0, "map": True, "hr": 1}) == ra.domain_point(
        {"sbp": 90, "dbp": 55.0, "map": True, "hr": 1}, ra.AUTHORITY_DOMAIN)


# == D · la ranura del adaptador: lo que admite y lo que no ========================================================
def test_d1_the_slot_is_empty_by_default_and_no_application_root_module_fills_it():
    assert ra.domain_adapter(PERFUSION) is None and ra.domain_adapter(PRESSURE) is None
    callers = []
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and "register_domain_adapter" in ast.dump(node.func):
                callers.append(path.name)
    assert callers == [], callers
    # Y la guarda de la etapa anterior sigue en pie: ningún módulo raíz nombra la capa de la Fase 9.
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        assert "perfusion_view.grant" not in text and "perfusion_view.wiring" not in text, path.name
        for naming in ("perfusion_authority.adapter", "perfusion_authority import",
                       "perfusion_authority.requirements"):
            assert naming not in text, (path.name, naming)


@pytest.mark.parametrize("domain_id,fake,why", [
    ("not_a_domain", adapter, "THE_AUTHORITY_GATE_ADMITS_NO_SUCH_DOMAIN"),
    ("pressure", adapter, "written by this module"),
])
def test_d2_registering_an_adapter_the_registry_does_not_admit_is_refused(domain_id, fake, why):
    with pytest.raises(ra.AuthorityDomainRefused) as refused:
        ra.register_domain_adapter(domain_id, fake)
    assert why in str(refused.value)
    assert ra.domain_adapter(PERFUSION) is None


def test_d3_an_adapter_that_declares_another_domain_or_another_grant_is_refused():
    class _WrongDomain:
        DOMAIN_ID = "pressure"
        GRANT_ID = grant.LIVE_GRANT_ID

    class _WrongGrant:
        DOMAIN_ID = adapter.DOMAIN_ID
        GRANT_ID = "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V11"

    with pytest.raises(ra.AuthorityDomainRefused) as first:
        ra.register_domain_adapter(adapter.DOMAIN_ID, _WrongDomain)
    assert "declares" in str(first.value)
    with pytest.raises(ra.AuthorityDomainRefused) as second:
        ra.register_domain_adapter(adapter.DOMAIN_ID, _WrongGrant)
    assert grant.LIVE_GRANT_ID in str(second.value)
    assert ra.domain_adapter(PERFUSION) is None
    # El adaptador real sí se registra, y registrarlo no concede nada.
    ra.register_domain_adapter(adapter.DOMAIN_ID, adapter)
    assert ra.domain_adapter(PERFUSION) is adapter
    assert adapter.grant_permits(case_id=CASE, environment="development", family=grant.FAMILY,
                                 domain=PERFUSION, lineage={"version_id": grant.LIVE_CORE_VERSION,
                                                            "digest": grant.LIVE_CORE_DIGEST})[0] is False


def test_d4_the_real_adapter_refuses_by_the_three_routes_of_its_own_grant():
    ok, reasons = adapter.grant_permits(case_id=CASE, environment="development", family=grant.FAMILY,
                                        domain=PERFUSION, lineage={"version_id": grant.LIVE_CORE_VERSION,
                                                                   "digest": grant.LIVE_CORE_DIGEST})
    assert ok is False
    assert any(grant.IS_NOT_ACTIVE in reason for reason in reasons), reasons
    assert len([reason for reason in reasons if grant.ACTIVATION_PENDING in reason]) == 8, reasons


# == E · la escritura completa y su aislamiento ====================================================================
def test_e1_the_write_rederives_the_number_its_two_words_and_its_two_hidden_derivations(gi_state):
    written = adapter.complete_write(gi_state, point={"crt": 6.44}, turn_before=gi_state,
                                     advanced_minutes=0, legacy_refill=5.0)
    assert written["observable"]["crt"] == 6.4, "el número es el que la pantalla muestra"
    import perfusion_view.wiring as wiring
    expected = wiring.coherent_labels(6.44, dict(gi_state["family_state"]["baseline"]))
    for label in adapter.DERIVED_LABELS:
        assert written["observable"][label] == expected[label], label
    for name in adapter.HIDDEN_DERIVATIONS:
        assert written["hidden"][name] != gi_state["hidden"][name], name
    # No muta lo que recibe.
    assert gi_state["observable"]["crt"] == 5.0


def test_e2_a_quiet_turn_leaves_the_mental_gate_exactly_where_the_engine_left_it(gi_state):
    written = adapter.complete_write(gi_state, point={"crt": 6.44}, turn_before=gi_state,
                                     advanced_minutes=0, legacy_refill=5.0)
    for name in adapter.GATE_STATE_FIELDS:
        # Lo que el motor no puso, la restauración tampoco lo pone: `mental_recovered` no existe todavía.
        assert (name in written["family_state"]) == (name in gi_state["family_state"]), name
        assert written["family_state"].get(name) == gi_state["family_state"].get(name), name
    assert adapter.gate_restoration_problems(
        written, {name: gi_state["family_state"][name] for name in adapter.GATE_STATE_FIELDS
         if name in gi_state["family_state"]}) == []


def test_e3_the_restoration_is_one_step_of_the_engines_own_arithmetic_and_reproduces_it(gi_state):
    """Comprobado contra el motor, no contra una copia de la fórmula: se avanza un minuto de verdad."""
    advanced = deepcopy(gi_state)
    family_engine.advance_clinical_time(advanced, 1)
    recovered = family_engine._perfusion_is_recovered({"observable": dict(gi_state["observable"])})
    step = adapter.legacy_gate_step(dict(gi_state["family_state"]), recovered=recovered)
    for name in adapter.GATE_STATE_FIELDS:
        assert (name in step) == (name in advanced["family_state"]), (name, step)
        assert step.get(name) == advanced["family_state"].get(name), (name, step,
                                                                     advanced["family_state"].get(name))
    # El retraso y el umbral se LEEN del motor, no se escriben aquí.
    assert "MENTAL_RECOVERY" in inspect.getsource(adapter.legacy_gate_step)
    assert int(dict(family_engine.MENTAL_RECOVERY)["delay_min"]) == 30


def test_e4_the_counter_never_goes_below_zero_and_the_flag_is_only_ever_set_to_true():
    assert adapter.legacy_gate_step({"perfusion_recovered_min": 0}, recovered=False)[
        "perfusion_recovered_min"] == 0
    delay = int(dict(family_engine.MENTAL_RECOVERY)["delay_min"])
    assert adapter.legacy_gate_step({"perfusion_recovered_min": delay - 1},
                                    recovered=True)["mental_recovered"] is True
    assert adapter.legacy_gate_step({"perfusion_recovered_min": 5, "mental_recovered": None},
                                    recovered=False)["mental_recovered"] is None
    assert adapter.legacy_gate_step({"perfusion_recovered_min": 5, "mental_recovered": True},
                                    recovered=False)["mental_recovered"] is True


@pytest.mark.parametrize("kwargs,refusal", [
    ({"point": {"crt": None}, "advanced_minutes": 0}, adapter.NO_VALUE),
    ({"point": {"crt": "5.0"}, "advanced_minutes": 0}, adapter.NO_VALUE),
    ({"point": {"crt": 6.4}, "advanced_minutes": 2, "legacy_refill": 5.0}, adapter.MULTI_MINUTE_TURN),
    ({"point": {"crt": 6.4}, "advanced_minutes": 1, "legacy_refill": None}, adapter.NO_LEGACY_REFILL),
])
def test_e5_each_thing_the_write_cannot_build_refuses_on_its_own_and_by_name(gi_state, kwargs, refusal):
    with pytest.raises(adapter.PerfusionWriteRefused) as refused:
        adapter.complete_write(gi_state, turn_before=gi_state, **kwargs)
    assert refusal in str(refused.value)
    # El control positivo con el mismo código: con todo bien dado, la escritura se construye.
    assert adapter.complete_write(gi_state, point={"crt": 6.44}, turn_before=gi_state,
                                  advanced_minutes=0, legacy_refill=5.0)["observable"]["crt"] == 6.4


def test_e6_without_a_pre_turn_state_or_an_arrival_anchor_the_write_refuses(gi_state):
    with pytest.raises(adapter.PerfusionWriteRefused) as first:
        adapter.complete_write(gi_state, point={"crt": 6.4}, turn_before=None, advanced_minutes=1,
                               legacy_refill=5.0)
    assert adapter.NO_TURN_BEFORE in str(first.value)
    stripped = {**deepcopy(gi_state),
                "family_state": {key: value for key, value in gi_state["family_state"].items()
                                 if key != "baseline"}}
    with pytest.raises(adapter.PerfusionWriteRefused) as second:
        adapter.complete_write(stripped, point={"crt": 6.4}, turn_before=stripped, advanced_minutes=0)
    assert adapter.NO_ARRIVAL in str(second.value)


def test_e7_the_transitional_layer_declares_the_destination_mechanism_the_mandate_demands():
    row = dict(adapter.TRANSITIONAL_LAYER)
    assert "solución transitoria de integración, no una afirmación fisiológica definitiva" in row["what_it_is"]
    assert "emerjan del estado fisiológico común" in row["destination_mechanism"]
    assert "mediante sus respectivos mecanismos" in row["destination_mechanism"]
    assert row["approved_by"].startswith("TR-4")
    assert row["retirement_criterion"] and "AST" in row["retirement_criterion"]
    assert "FACULTY_DECISION_ON_THE_MENTAL_STATUS_GATE" in row["what_it_is_not"]


# == F · dentro de la transacción del turno ========================================================================
def _transaction(domain, **kwargs):
    base = {"minute": 11, "case_id": CASE, "domain": domain, "snapshot": dict(TEST_ONLY_SNAPSHOT)}
    base.update(kwargs)
    return ra.AuthorityTransaction(**base)


def test_f1_the_transaction_carries_the_pre_turn_state_and_the_minutes_it_crossed(gi_state):
    transaction = _transaction(PERFUSION)
    transaction.capture(gi_state, turn_before=gi_state, advanced_minutes=1)
    assert transaction.turn_before is not None and transaction.advanced_minutes == 1
    assert transaction.isolation is None, "nada se restaura hasta que se escribe"
    # El camino de la presión no las necesita y sigue funcionando sin ellas.
    pressure = _transaction(PRESSURE).capture(gi_state)
    assert pressure.turn_before is None and pressure.advanced_minutes == 0


def test_f2_a_perfusion_commit_writes_the_domain_restores_the_gate_and_records_what_it_restored(gi_state,
                                                                                               configured):
    _needs_a_certified_lineage()
    ra.register_domain_adapter(adapter.DOMAIN_ID, _TestOnlyAdapter)
    transaction = _transaction(PERFUSION, minute=int(gi_state["sim_time"]))
    transaction.capture(gi_state, turn_before=gi_state, advanced_minutes=0)
    transaction.compute({"crt": 6.44}, ra.domain_point(gi_state["observable"], PERFUSION))
    assert transaction.validate(replay_digest=DIGEST, expected_digest=DIGEST, unsupported=()), \
        transaction.failures
    prepared = transaction.commit(gi_state, environ=_environ())
    assert transaction.state == ra.COMMITTED and list(transaction.committed) == ["crt"]
    assert prepared["observable"]["crt"] == 6.4
    assert prepared["observable"]["peripheral_perfusion"] != gi_state["observable"]["peripheral_perfusion"]
    for name in adapter.GATE_STATE_FIELDS:
        assert (name in prepared["family_state"]) == (name in gi_state["family_state"]), name
        assert prepared["family_state"].get(name) == gi_state["family_state"].get(name), name
    row = dict(transaction.isolation or {})
    assert row["kind"] == ra.GATE_NEUTRALITY_RESTORATION and row["domain"] == "perfusion"
    assert row["the_restoration_was_measured_against_the_legacy_step"] is True
    assert sorted(row["restored_state_fields"]) == sorted(adapter.GATE_STATE_FIELDS)
    assert sorted(row["rederived_display_labels"]) == sorted(adapter.DERIVED_LABELS)
    assert sorted(row["rederived_hidden"]) == sorted(adapter.HIDDEN_DERIVATIONS)
    assert dict(transaction.record())["isolation"] == row
    # Y el estado que el llamante pasó no se mutó.
    assert gi_state["observable"]["crt"] == 5.0


def test_f3_a_commit_whose_restoration_cannot_be_computed_aborts_and_writes_nothing(gi_state, configured):
    _needs_a_certified_lineage()
    ra.register_domain_adapter(adapter.DOMAIN_ID, _TestOnlyAdapter)
    transaction = _transaction(PERFUSION, minute=int(gi_state["sim_time"]))
    transaction.capture(gi_state, turn_before=gi_state, advanced_minutes=3)   # tres minutos: no hay relleno por minuto
    transaction.compute({"crt": 6.44}, ra.domain_point(gi_state["observable"], PERFUSION))
    assert transaction.validate(replay_digest=DIGEST, expected_digest=DIGEST, unsupported=())
    with pytest.raises(ra.AuthorityRefused) as refused:
        transaction.commit(gi_state, environ=_environ())
    assert adapter.MULTI_MINUTE_TURN in str(refused.value)
    assert transaction.state == ra.ABORTED and transaction.committed == () and transaction.rollback


def test_f4_without_an_adapter_a_perfusion_commit_is_refused_by_name(gi_state, configured):
    _needs_a_certified_lineage()
    transaction = _transaction(PERFUSION, minute=int(gi_state["sim_time"]))
    transaction.capture(gi_state, turn_before=gi_state, advanced_minutes=0)
    transaction.compute({"crt": 6.44}, ra.domain_point(gi_state["observable"], PERFUSION))
    assert transaction.validate(replay_digest=DIGEST, expected_digest=DIGEST, unsupported=())
    with pytest.raises(ra.AuthorityRefused) as refused:
        transaction.commit(gi_state, environ=_environ())
    assert ra.NO_ADAPTER_REGISTERED in str(refused.value)
    assert transaction.state == ra.ABORTED and transaction.committed == ()


def test_f5_a_write_that_moved_the_gate_is_measured_against_the_legacy_step_and_aborts(gi_state, configured):
    """El aislamiento **no descansa en la contención**: `mental_recovered` es un campo declarado de la restauración,
    así que la contención lo deja pasar. Lo que lo cierra es que la transacción MIDE la restauración contra el paso
    heredado recalculado, y aborta."""
    _needs_a_certified_lineage()
    class _MovesTheGate(_TestOnlyAdapter):
        @staticmethod
        def complete_write(prepared, **kwargs):
            out = adapter.complete_write(prepared, **kwargs)
            out["family_state"] = {**out["family_state"], "mental_recovered": True}
            return out

    ra.register_domain_adapter(adapter.DOMAIN_ID, _MovesTheGate)
    moved = _MovesTheGate.complete_write(gi_state, point={"crt": 6.44}, turn_before=gi_state,
                                         advanced_minutes=0, legacy_refill=5.0)
    assert not ra.write_containment_problems(gi_state, moved, PERFUSION), "la contención no lo ve"
    transaction = _transaction(PERFUSION, minute=int(gi_state["sim_time"]))
    transaction.capture(gi_state, turn_before=gi_state, advanced_minutes=0)
    transaction.compute({"crt": 6.44}, ra.domain_point(gi_state["observable"], PERFUSION))
    assert transaction.validate(replay_digest=DIGEST, expected_digest=DIGEST, unsupported=())
    with pytest.raises(ra.AuthorityRefused) as refused:
        transaction.commit(gi_state, environ=_environ())
    assert ra.GATE_NEUTRALITY_RESTORATION in str(refused.value)
    assert adapter.GATE_NOT_RESTORED in str(refused.value)
    assert transaction.state == ra.ABORTED and transaction.committed == ()


def test_f5b_an_adapter_that_cannot_judge_its_own_restoration_does_not_write(gi_state, configured):
    _needs_a_certified_lineage()
    class _CannotJudge:
        DOMAIN_ID, GRANT_ID = adapter.DOMAIN_ID, adapter.GRANT_ID
        grant_permits = staticmethod(lambda **run: (True, []))
        complete_write = staticmethod(lambda prepared, **kwargs: adapter.complete_write(prepared, **kwargs))

    ra.register_domain_adapter(adapter.DOMAIN_ID, _CannotJudge)
    transaction = _transaction(PERFUSION, minute=int(gi_state["sim_time"]))
    transaction.capture(gi_state, turn_before=gi_state, advanced_minutes=0)
    transaction.compute({"crt": 6.44}, ra.domain_point(gi_state["observable"], PERFUSION))
    assert transaction.validate(replay_digest=DIGEST, expected_digest=DIGEST, unsupported=())
    with pytest.raises(ra.AuthorityRefused) as refused:
        transaction.commit(gi_state, environ=_environ())
    assert "cannot judge its own restoration" in str(refused.value)
    assert transaction.state == ra.ABORTED


def test_f6_the_validation_admits_the_registered_domain_and_refuses_an_inadmissible_one(gi_state):
    for domain, admitted in ((PRESSURE, True), (PERFUSION, True), (("crt", "extremities"), False),
                             (("sbp", "dbp"), False)):
        transaction = _transaction(domain, minute=int(gi_state["sim_time"]))
        transaction.capture(gi_state).compute({name: 1.0 for name in domain})
        transaction.validate(replay_digest=DIGEST, expected_digest=DIGEST, unsupported=())
        assert ("domain_coherent" not in transaction.failures) is admitted, (domain, transaction.failures)


# == G · la lista medida de lo que falta ===========================================================================
def test_g1_three_of_the_four_technical_requirements_are_closed_in_the_tree_and_the_fourth_is_the_lineage():
    """Los tres que esta etapa cierra se miden en el árbol. El cuarto **no es de esta etapa**: es el estado real del
    linaje, y por eso esta prueba lee el mismo veredicto que la compuerta y no una constante."""
    import runtime_shadow_evidence as lineage_module
    found = requirements.status()
    three = sorted(["AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN", "THE_LEGACY_REASSERTION_OF_THE_FIELD",
                    "THE_GATE_NEUTRALITY_RESTORATION_IS_WIRED"])
    assert sorted(set(found["technical_closed"]) - {"CERTIFIED_ACTIVE_CORE_LINEAGE"}) == three, \
        found["technical_closed"]
    assert len(found["faculty_pending"]) == 4
    lineage = next(row for row in found["conditions"] if row["id"] == "CERTIFIED_ACTIVE_CORE_LINEAGE")
    # *[`TD-1600`, 2026-12-31: antes esto comparaba contra `grant.CORE_VERSION`, la constante de la VERSIÓN 1 de
    #   la concesión. Esa constante no se mueve nunca —una concesión no se edita— y la concesión se había quedado
    #   tres re-ligaciones atrás del miembro activo, así que la prueba falló al abrirse la octava enmienda y lo que
    #   medía era el pin, no la condición. Lo que la condición pide es que el miembro ACTIVO esté certificado, y la
    #   re-ligación es que la concesión VIVA lo nombre: se comprueban las dos cosas, por su regla.]*
    assert lineage["measured"]["active_core"] == rs.CORE_LINEAGE[-1].version_id
    assert (grant.LIVE_CORE_VERSION, grant.LIVE_CORE_DIGEST) == (rs.CORE_LINEAGE[-1].version_id,
                                                                 rs.CORE_LINEAGE[-1].digest)
    certified = lineage_module.core_lineage_ok()
    assert lineage["measured"]["gate_accepts_it"] is certified
    assert (found["technical_open"] == []) is certified, found["technical_open"]
    if not certified:
        assert found["technical_open"] == ["CERTIFIED_ACTIVE_CORE_LINEAGE"], found["technical_open"]
        assert lineage["record_is_current"] is True, "la frase del registro sigue siendo cierta para ésta"


def test_g2_measuring_a_requirement_as_closed_does_not_satisfy_it_in_the_grant(gi_state):
    found = requirements.status()
    assert found["the_grant_record_is_unchanged"] is True
    assert found["activation_problems_still_names_all_eight"] == 8
    assert found["permits_is_still_false"] is True
    assert grant.LIVE_GRANT["fingerprint"] == grant.LIVE_GRANT_FINGERPRINT == found["grant_fingerprint"]
    assert grant.LIVE_GRANT["status"] == grant.STATUS_PREPARED != grant.STATUS_ACTIVE
    for registered in grant.REGISTERED_GRANTS:
        for item in registered["activation_conditions"]:
            assert dict(item)["satisfied"] is False, (registered["grant_id"], dict(item)["id"])


def test_g3_the_reading_says_what_moved_since_the_record_instead_of_rewriting_it():
    found = requirements.status()
    moved = {row["id"]: row["what_moved_since_the_record"] for row in found["conditions"]
             if row["what_moved_since_the_record"]}
    # El linaje no tiene entrada: cuando se cierre lo hará la certificación, no esta etapa, y la frase del
    # registro seguirá siendo la correcta.
    assert sorted(moved) == sorted(set(found["technical_closed"]) - {"CERTIFIED_ACTIVE_CORE_LINEAGE"})
    assert "TD-652" in moved["AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN"]
    for identifier, text in moved.items():
        assert len(text) > 80, identifier
    assert len(requirements.what_this_reading_does_not_do()) == 5
    # Y la frase `today` del registro sellado sigue ahí, sin tocar.
    gate_row = next(dict(item) for item in grant.ACTIVATION_CONDITIONS
                    if item["id"] == "AUTHORITY_GATE_ADMITS_THE_PERFUSION_DOMAIN")
    assert "AUTHORITY_DOMAIN == ('sbp', 'dbp', 'map')" in gate_row["today"]


def test_g4_the_four_faculty_requirements_are_not_measured_and_say_whose_they_are():
    for row in requirements.status()["conditions"]:
        if row["kind"] == grant.FACULTY_OR_CLINICAL_APPROVAL:
            assert row["measured"] is None and row["verdict"] == requirements.NOT_OURS
            assert row["record_is_current"] is None
            assert "docente" in row["grant_says"]["who_closes_it"] or "decisión" in \
                   row["grant_says"]["who_closes_it"], row


# == H · el sobre ==================================================================================================
def test_h1_nothing_of_this_stage_claims_an_authority_it_does_not_have():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    import perfusion_view as view
    assert view.COMMON_VIEW_READERS == frozenset() and view.UNROUTED_DOMAIN_READERS_REMAIN is True
    assert len(adapter.what_this_adapter_does_not_do()) == 6
    assert ra.AUTHORITY_DOMAINS["perfusion"].live is False


def test_h2_the_census_of_application_root_modules_does_not_move():
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
    for name in ("perfusion_authority/adapter.py", "perfusion_authority/requirements.py"):
        assert (ROOT / name).is_file(), name
    assert not (ROOT / "runtime_perfusion_authority.py").exists()


def test_h3_this_stage_calls_no_ai_touches_no_network_and_reads_no_clock():
    for name in ("perfusion_authority/adapter.py", "perfusion_authority/requirements.py"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for token in ("anthropic", "openai", "ai_interpreter", "requests.", "urllib", "socket",
                      "random.", "datetime.now", "time.time"):
            assert token not in text, f"{name}: {token}"


def test_h4_no_sealed_module_was_edited_by_this_stage():
    """*[2026-12-31, `TD-891` (adaptación declarada, misma forma que `test_perfusion_grant.test_r3` el 2026-12-30).
    `2d8292ca` es anterior a la apertura de las Enmiendas 6 y 7, así que desde entonces `clinical_core/` cambia con
    todo derecho -- las enmiendas SON ese cambio -- y `docs/revision/` crece, que es lo único que ese directorio puede
    hacer. `changed == []` afirmaba «nada sellado se movió desde antes de las enmiendas», que no es lo que esta prueba
    quiere decir; lo que quiere decir es que **esta etapa** no editó nada sellado. Se comprueba ahora en tres partes y
    sigue mordiendo en las tres: los cinco módulos de motor, lector y banco siguen BYTE A BYTE intactos (medido: 0
    rutas), cada ruta de `clinical_core/` que cambió está DECLARADA por un miembro del linaje y `validation/` vacío,
    y en `docs/revision/` no hay un solo borrado ni la modificación de un registro indexado que el linaje no declare
    -- medido hoy: 7 añadidos, 0 borrados, 4 modificados y los 4 explicados.]*
    """
    import importlib
    import json
    import subprocess

    def diff(*paths, status=False):
        flag = "--name-status" if status else "--name-only"
        out = subprocess.run(["git", "diff", flag, "2d8292ca7e4887fbf602703f6639f6f53baf7353", "--", *paths],
                             cwd=ROOT, capture_output=True, text=True, check=False).stdout
        return out.split("\n") if status else out.split()

    # 1 · el motor heredado, el lector, el banco y la capa de trayectorias: intactos, sin excepción ninguna
    assert diff("family_parser.py", "active_order_context.py", "family_engine.py", "clinical_cases.py",
                "validation", "development_trajectory.py") == []
    # 2 · el núcleo: toda ruta que cambió la declara un miembro del linaje (su `OWN`, su `REVERSAL` o su registro)
    import runtime_shadow as rs
    declarados = set()
    for member in rs.CORE_LINEAGE:
        if member.record:
            declarados.add(member.record)
        if member.reversal:
            stage = importlib.import_module(member.reversal)
            declarados |= set(getattr(stage, "OWN", ())) | set(getattr(stage, "REVERSAL", {}))
    assert declarados, "un linaje que no declara nada no es una línea de base: falla cerrado"
    assert sorted(set(diff("clinical_core")) - declarados) == []
    # 3 · los registros sellados: 0 borrados, y ninguna modificación de un registro indexado fuera del linaje
    indexados = set(json.loads((ROOT / "docs/revision/HISTORICAL_RECORD_INDEX.json").read_text(
        encoding="utf-8"))["records"])
    fuera = []
    for fila in diff("docs/revision", status=True):
        estado, _, ruta = fila.partition("\t")
        ruta = ruta.strip()
        if not ruta:
            continue
        if estado.startswith(("D", "R")):
            fuera.append(f"{estado}:{ruta}")
        elif (estado.startswith("M") and ruta.rsplit("/", 1)[-1] in indexados
              and ruta not in declarados and ruta.rsplit("/", 1)[-1] != "HISTORICAL_RECORD_INDEX.json"):
            fuera.append(f"{estado}:{ruta}")
    assert fuera == [], fuera
