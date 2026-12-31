"""FD-P9-04: las pruebas de la concesión del relleno capilar y de su cableado.

Cada garantía viene con su **control negativo** y cada control negativo muerde **solo**: se rompe exactamente una
condición y se comprueba que la negativa que aparece es la suya y que la concesión intacta no la da. Un bloque de
condiciones rotas a la vez no demuestra que ninguna muerda.

Nada de lo que hay aquí activa la concesión, escribe en un encuentro vivo, toca `clinical_core/`, el lector,
`family_engine.py` ni ningún registro sellado.
"""
from __future__ import annotations

import pathlib
from unittest import mock

import pytest

import perfusion_view as view
from perfusion_view import grant, wiring

ROOT = pathlib.Path(__file__).resolve().parent

#: El arribo de uno de los dos casos, tal como el banco lo declara. Se usa para la banda de histéresis.
ARRIVAL = {"crt": 5, "peripheral_perfusion": "impaired", "extremities": "Cool"}


def _plain(value):
    if isinstance(value, dict) or hasattr(value, "keys"):
        return {str(key): _plain(item) for key, item in dict(value).items()}
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value


def _variant(reseal: bool = True, **changes) -> dict:
    """El cuerpo de la concesión viva con exactamente lo que se le diga cambiado.

    Se vuelve a sellar con su propia huella (``reseal``) para que la negativa que se mide sea la del campo roto y no
    la del sello: con ``reseal=False`` lo que se mide es el sello. La huella FIJADA sigue sin casar en los dos casos,
    que es justo lo que se quiere —una concesión editada nunca pasa—, y por eso cada prueba comprueba que la negativa
    **suya** aparece y que la concesión intacta **no** la da.
    """
    body = {key: _plain(item) for key, item in dict(grant.LIVE_GRANT).items() if key != "fingerprint"}
    body.update({key: _plain(item) for key, item in changes.items()})
    return {**body, "fingerprint": (grant.fingerprint_of(body) if reseal
                                    else dict(grant.LIVE_GRANT)["fingerprint"])}


def _refuses(variant, name: str) -> bool:
    return any(str(item).startswith(name) for item in grant.grant_problems(variant))


# == G · la concesión: registrada, inmutable, con huella y negada ===============================================
def test_g1_the_grant_is_registered_immutable_and_fingerprinted():
    # *[`TD-1600`, 2026-12-31: antes esto fijaba `LIVE_GRANT_ID == "..._V1"`, un literal al miembro más nuevo que
    #   envejece solo en cuanto se emite una versión. Lo que hay que proteger es la REGLA: la versión viva es una
    #   registrada, con su huella fijada, a la que ninguna otra supera, y toda otra registrada está superada.]*
    assert grant.LIVE_GRANT_ID in grant.GRANTS_BY_ID and grant.LIVE_GRANT_ID not in grant.SUPERSEDED
    assert set(grant.SUPERSEDED) == set(grant.GRANTS_BY_ID) - {grant.LIVE_GRANT_ID}
    assert grant.registered_grant(grant.LIVE_GRANT_ID, grant.LIVE_GRANT_FINGERPRINT) is not None
    for body, pinned in ((grant.GRANT, grant.GRANT_FINGERPRINT), (grant.GRANT_V2, grant.GRANT_FINGERPRINT_V2)):
        assert grant.fingerprint_of(dict(body)) == dict(body)["fingerprint"] == pinned
    with pytest.raises(TypeError):
        grant.GRANT["status"] = grant.STATUS_ACTIVE                      # el cuerpo está congelado
    with pytest.raises(TypeError):
        grant.GRANT["mental_status_gate"]["authority_over_consciousness"] = True
    assert grant.grant_problems(grant.GRANT) == [], "la concesión registrada es una concesión bien formada"


def test_g2_the_grant_names_the_family_the_two_cases_the_observable_and_the_mental_gate():
    body = dict(grant.GRANT)
    assert body["family"] == "gi_bleed"
    assert tuple(body["cases"]) == ("gi_bleed_57m", "gi_bleed_72f")
    observable = dict(body["observable"])
    assert observable["application_field"] == "crt" and observable["core_field"] == "crt_s"
    assert tuple(observable["derived_labels"]) == ("peripheral_perfusion", "extremities")
    gate = dict(body["mental_status_gate"])
    assert gate["site"] == "family_engine.py::_perfusion_is_recovered"
    assert gate["the_gate_reads_the_refill"] is True
    assert gate["authority_over_consciousness"] is False and gate["writes_mental_status"] is False
    assert gate["isolation"] == grant.ISOLATION_KIND
    assert gate["the_physiological_relation_is_removed"] is False
    assert gate["the_restoration_can_only_restore_never_choose"] is True
    for excluded in ("consciousness", "mental_status", "sbp", "dbp", "map"):
        assert excluded in body["excluded_domains"]


def test_g3_the_grant_is_prepared_and_permits_refuses_by_three_independent_routes():
    assert dict(grant.GRANT)["status"] == grant.STATUS_PREPARED != grant.STATUS_ACTIVE
    ok, why = grant.permits(case_id="gi_bleed_57m", environment="development", family="gi_bleed",
                            domain=grant.DOMAIN, snapshot_id=grant.PERFUSION_SNAPSHOT_UNSET,
                            lineage={"version_id": grant.LIVE_CORE_VERSION, "digest": grant.LIVE_CORE_DIGEST})
    assert ok is False
    assert any(item.startswith(grant.IS_NOT_ACTIVE) for item in why), "el estado basta por sí solo"
    assert any(item.startswith(grant.ACTIVATION_PENDING) for item in why), "y las condiciones también"
    # La tercera vía: el registro. Con el registro roto se niega aunque las otras dos se dieran por buenas.
    assert grant.grant_problems(_variant(kind="something else")), "el registro es una vía propia"
    # Y con TODAS las condiciones dadas por satisfechas sigue negándose, por el estado.
    every = [item["id"] for item in grant.ACTIVATION_CONDITIONS]
    ok, why = grant.permits(case_id="gi_bleed_57m", environment="development", family="gi_bleed",
                            domain=grant.DOMAIN, snapshot_id=grant.PERFUSION_SNAPSHOT_UNSET,
                            lineage={"version_id": grant.LIVE_CORE_VERSION, "digest": grant.LIVE_CORE_DIGEST},
                            assume_satisfied=every)
    assert ok is False and [item for item in why if item.startswith(grant.IS_NOT_ACTIVE)]


@pytest.mark.parametrize("changes, refusal", [
    ({"kind": "FACULTY_SOMETHING_ELSE"}, grant.WRONG_KIND),
    ({"authority_mode": "PRESSURE_ONLY"}, grant.WRONG_MODE),
    ({"purpose": "PRODUCTION"}, grant.WRONG_PURPOSE),
    ({"status": grant.STATUS_ACTIVE}, grant.NOT_PREPARED),
    ({"decision_reference": "   "}, grant.NO_DECISION),
    ({"grant_id": "GI_PERFUSION_DEVELOPMENT_AUTHORITY_GRANT_V9"}, grant.NOT_IN_REGISTRY_ID),
    # *[`TD-1600`: era `{"grant_version": 2}`, y la versión 2 pasó a ser la registrada y viva, así que la
    #   negativa dejó de morder. Se mide por la regla: un número de versión que NINGUNA registrada lleva.]*
    ({"grant_version": 1 + max(dict(item)["grant_version"] for item in grant.REGISTERED_GRANTS)},
     grant.NOT_IN_REGISTRY_ID),
    ({"domain": ("crt", "sbp")}, grant.DOMAIN_NOT_PERFUSION),
    ({"observable": {"application_field": "crt_s", "core_field": "crt_s", "unit": "s", "displayed_decimals": 1,
                     "the_two_names_differ": True, "derived_labels": grant.DERIVED_LABELS}}, grant.CORE_FIELD_WRONG),
    ({"observable": {"application_field": "crt", "core_field": "crt_s", "unit": "s", "displayed_decimals": 1,
                     "the_two_names_differ": True, "derived_labels": ("peripheral_perfusion",)}}, grant.LABELS_WRONG),
    ({"excluded_domains": ("collapse",)}, grant.EXCLUSION_MISSING),
    ({"excluded_domains": grant.EXCLUDED_DOMAINS + ("crt",)}, grant.EXCLUSION_OVERLAPS),
    ({"family": "pulmonary_edema"}, grant.FAMILY_MISMATCH),
    ({"cases": ("gi_bleed_57m",)}, grant.CASE_NOT_NAMED),
    ({"environments": ("production",)}, grant.ENVIRONMENT_NOT_NAMED),
    ({"window": {"max_minute": 999, "basis": "otro"}}, grant.WINDOW_WRONG),
    ({"core_lineage": {"version_id": "PHASE2_AMENDMENT_6", "digest": "0" * 64,
                       "certification_today": "CANDIDATE"}}, grant.CORE_MISMATCH),
])
def test_g4_every_bound_dimension_refuses_on_its_own(changes, refusal):
    """Cada dimensión que la concesión liga, rota una a una, da **su** negativa, y la intacta no la da."""
    assert _refuses(_variant(**changes), refusal), f"romper {sorted(changes)} tendría que dar {refusal}"
    assert not _refuses(grant.GRANT, refusal), f"la concesión intacta no da {refusal}"


def test_g5_the_snapshot_the_reader_and_the_gate_blocks_each_refuse_on_their_own():
    """Las cuatro condiciones que son propias de ESTE dominio, cada una sola."""
    assert _refuses(_variant(perfusion_snapshot={"id": "SOME_SNAPSHOT_V1", "faculty_status": "NOT_APPROVED",
                                                 "why_it_is_unset": "x", "no_magnitude_was_chosen_here": True}),
                    grant.SNAPSHOT_WRONG), "nombrar una instantánea que nadie aprobó se niega"
    assert _refuses(_variant(perfusion_snapshot={"id": grant.PERFUSION_SNAPSHOT_UNSET,
                                                 "faculty_status": "APPROVED_FOR_DEVELOPMENT_EXPERIMENT",
                                                 "why_it_is_unset": "x", "no_magnitude_was_chosen_here": True}),
                    grant.SNAPSHOT_WRONG), "declararla aprobada se niega"
    reader = {**_plain(dict(grant.GRANT)["reader"]), "this_grant_lifts_no_freeze": False}
    assert _refuses(_variant(reader=reader), grant.READER_WRONG), "levantar un congelamiento se niega"
    gate = _plain(dict(grant.GRANT)["mental_status_gate"])
    assert _refuses(_variant(mental_status_gate={**gate, "authority_over_consciousness": True}),
                    grant.MENTAL_GATE_CLAIMS_AUTHORITY)
    assert _refuses(_variant(mental_status_gate={**gate, "writes_mental_status": True}),
                    grant.MENTAL_GATE_CLAIMS_AUTHORITY)
    assert _refuses(_variant(mental_status_gate={**gate, "isolation": "CUT_THE_COUPLING"}), grant.MENTAL_GATE_WRONG)
    assert _refuses(_variant(mental_status_gate={**gate, "the_restoration_can_only_restore_never_choose": False}),
                   grant.MENTAL_GATE_WRONG)
    # Y lo que el mandato prohíbe EXPRESAMENTE: borrar la relación en vez de aislar el disparo.
    assert _refuses(_variant(mental_status_gate={**gate, "the_physiological_relation_is_removed": True}),
                    grant.RELATION_REMOVED)
    assert _refuses(_variant(mental_status_gate={**gate, "physiological_relation": "NONE"}), grant.RELATION_REMOVED)
    for name in ("the_physiological_relation_is_removed", "physiological_relation"):
        assert not _refuses(grant.GRANT, grant.RELATION_REMOVED), name


def test_g6_the_coherence_the_failure_policy_and_the_earlier_grants_each_refuse_on_their_own():
    coherent = _plain(dict(grant.GRANT)["coherent_source"])
    for key in ("labels_are_rederived_from_the_displayed_number",
                "the_full_legacy_derivation_is_reproduced_including_its_hysteresis_band",
                "a_number_of_one_engine_with_a_label_of_the_other_is_refused_by_name"):
        assert _refuses(_variant(coherent_source={**coherent, key: False}), grant.COHERENCE_WRONG), key
    policy = _plain(dict(grant.GRANT)["failure_policy"])
    for key in ("silent_fallback_to_the_legacy_engine", "silent_fallback_to_the_pressure_grant"):
        assert _refuses(_variant(failure_policy={**policy, key: True}), grant.FAILURE_POLICY_WRONG), key
    assert _refuses(_variant(failure_policy={**policy, "after_the_first_commit": "CONTINUE"}),
                    grant.FAILURE_POLICY_WRONG)
    extends = _plain(dict(grant.GRANT)["extends"])
    for key in ("mutates_an_earlier_grant", "supersedes_an_earlier_grant"):
        assert _refuses(_variant(extends={**extends, key: True}), grant.EARLIER_GRANT_MUTATED), key
    assert _refuses(_variant(extends={**extends, "pressure_scope_unchanged": False}), grant.EARLIER_GRANT_MUTATED)
    assert _refuses(_variant(not_granted=("production",)), grant.NOT_GRANTED_INCOMPLETE)


def test_g7_the_activation_conditions_travel_inside_the_grant_and_none_claims_to_be_satisfied():
    conditions = [dict(item) for item in dict(grant.GRANT)["activation_conditions"]]
    assert len(conditions) == len(grant.ACTIVATION_CONDITIONS) == 8
    assert all(item["satisfied"] is False for item in conditions)
    assert _refuses(_variant(activation_conditions=conditions[:-1]), grant.ACTIVATION_CONDITIONS_WRONG)
    claimed = [{**item, "satisfied": True} if index == 0 else item for index, item in enumerate(conditions)]
    assert _refuses(_variant(activation_conditions=claimed), grant.ACTIVATION_CLAIMED_SATISFIED)


def test_g8_the_fingerprint_the_forbidden_claims_and_a_non_grant_each_refuse_on_their_own():
    assert _refuses(_variant(reseal=False, family="pulmonary_edema"), grant.FINGERPRINT_MISMATCH)
    assert _refuses(_variant(family="pulmonary_edema"), grant.FINGERPRINT_NOT_PINNED), "una concesión editada no pasa"
    for claim in grant.FORBIDDEN_CLAIMS:
        assert _refuses(_variant(issued_by_role=claim), grant.FORBIDDEN_CLAIM), claim
    assert grant.grant_problems(None) == [grant.NOT_A_GRANT]
    assert grant.grant_problems("una concesión") == [grant.NOT_A_GRANT]
    assert grant.grant_problems({**_variant(), "kind": grant.TEST_ONLY_FIXTURE_KIND}) == [
        grant.TEST_ONLY_GRANT_NOT_LOADABLE], "un fijador de prueba no es cargable, y se niega antes que nada"


def test_g9_permits_refuses_a_run_that_does_not_name_every_dimension_it_binds():
    full = {"case_id": "gi_bleed_57m", "environment": "development", "family": "gi_bleed", "domain": grant.DOMAIN,
            "snapshot_id": grant.PERFUSION_SNAPSHOT_UNSET,
            "lineage": {"version_id": grant.LIVE_CORE_VERSION, "digest": grant.LIVE_CORE_DIGEST}}
    for name in ("case_id", "environment", "family", "lineage"):
        ok, why = grant.permits(**{**full, name: None})
        assert ok is False and why == [f"{grant.RUN_DIMENSION_NOT_NAMED}: {name}"], name
    ok, why = grant.permits(**{**full, "domain": ("sbp", "dbp", "map")})
    assert ok is False and why == [grant.DOMAIN_NOT_PERFUSION]
    ok, why = grant.permits(**{**full, "case_id": "gi_bleed_90x"})
    assert ok is False and any(item.startswith(grant.CASE_NOT_NAMED) for item in why)


def test_g10_each_activation_condition_bites_on_its_own():
    """Se dan por satisfechas todas menos una y **la que queda se niega sola**, por su propio nombre."""
    ids = [item["id"] for item in grant.ACTIVATION_CONDITIONS]
    for identity in ids:
        others = [name for name in ids if name != identity]
        pending = grant.activation_problems(assume_satisfied=others)
        assert len(pending) == 1 and identity in pending[0], identity
    assert grant.activation_problems(assume_satisfied=ids) == [], "el control positivo: con todas, no queda ninguna"
    assert len(grant.activation_problems()) == len(ids), "y sin ninguna dada, faltan todas"


def test_g11_the_grant_module_reads_nothing_of_the_repository():
    """Una concesión es un dato: si importara el repositorio, algo podría alcanzar el registro a través de ella."""
    source = (ROOT / "perfusion_view" / "grant.py").read_text(encoding="utf-8")
    assert "import " in source
    imports = [line.strip() for line in source.splitlines()
               if line.startswith("import ") or line.startswith("from ")]
    assert set(imports) <= {"from __future__ import annotations", "import hashlib", "import json",
                            "from types import MappingProxyType", "from typing import Any, Mapping, Sequence"}, imports
    for forbidden in ("anthropic", "openai", "requests", "urllib", "socket", "random.", "datetime.now"):
        assert forbidden not in source, forbidden


# == I · el aislamiento de la compuerta del estado mental =======================================================
def test_i1_the_coupling_is_real_and_measured_before_being_isolated():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.consciousness_coupling()
    assert measured["arms"] == 8
    # Medido: 1 de los 8 brazos cambia el veredicto de la compuerta, en 27 de sus 60 minutos, y ahí la recuperación
    # que el motor heredado fija nunca ocurriría. No se afirma «es pequeño»: se dice el número.
    assert measured["minutes_where_the_gate_changes_its_verdict"] == 27
    assert measured["arms_where_the_recovery_flag_moves"] == ("gi_bleed_57m|two_units_of_blood",)
    arm = measured["per_arm"]["gi_bleed_57m|two_units_of_blood"]
    assert arm["legacy_recovered_at"] == 94 and arm["common_recovered_at"] is None
    assert arm["worst_counter_gap"] == 46
    # Y la otra mitad del hallazgo: en ESTOS dos casos la palabra no se movería, porque los dos llegan «Alert». Es
    # una propiedad del caso, no del mecanismo, y por eso no cuenta como garantía.
    assert measured["cases_where_the_word_could_move"] == ()
    assert all(item["arrival_mental_status"] == "Alert" for item in measured["per_arm"].values())


def test_i2_the_single_pass_counterfactual_is_exact_because_the_flag_feeds_only_the_word():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.the_flag_feeds_only_the_word()
    touched = set(measured["functions_that_touch_the_flag_or_its_counter"])
    assert touched == {"_minute::perfusion_recovered_min", "_minute::mental_recovered",
                       "_mental_after_recovery::mental_recovered"}, touched
    source = (ROOT / "family_engine.py").read_text(encoding="utf-8")
    assert "crt = _clamp(float(base.get(\"crt\") or 2) + (circulation - 1) * 4, 2, 8)" in source, (
        "el relleno sale del arribo y de la circulación: el indicador no vuelve a entrar en él")


def test_i3_the_restoration_can_only_restore_and_never_choose():
    before = {"observable": {"crt": 5.0, "sbp": 88, "spo2": 97},
              "family_state": {"perfusion_recovered_min": 17, "mental_recovered": False}}
    after = wiring.isolated_write(before, value=3.4, arrival=ARRIVAL)
    assert after["observable"]["crt"] == 3.4, "el relleno sí se mueve"
    assert after["family_state"] == before["family_state"], "y la compuerta no"
    assert wiring.restoration_can_only_restore(before, after) is True
    assert before["observable"]["crt"] == 5.0, "y no muta el estado que recibe"
    # El control negativo: cualquier otro valor de la compuerta se detecta, incluidos los dos campos por separado.
    for field, value in (("perfusion_recovered_min", 18), ("mental_recovered", True)):
        moved = {**after, "family_state": {**after["family_state"], field: value}}
        assert wiring.restoration_can_only_restore(before, moved) is False, field
        problems = wiring.write_problems(before, moved, value=3.4, arrival=ARRIVAL)
        assert any(item.startswith(wiring.GATE_NOT_ISOLATED) and field in item for item in problems), field


def test_i4_the_isolation_holds_over_every_minute_of_the_arm_that_diverges():
    """No sobre un ejemplo: sobre los 27 minutos medidos en que la compuerta cambiaría de veredicto."""
    import test_perfusion_grant_analysis as analysis
    run = analysis.trajectories()["gi_bleed_57m|two_units_of_blood"]
    diverging = set(analysis.consciousness_coupling()["per_arm"]["gi_bleed_57m|two_units_of_blood"]["which_minutes"])
    checked = 0
    for row in run["rows"]:
        if row["minute"] not in diverging:
            continue
        before = {"observable": {"crt": row["crt"], "sbp": row["sbp"], "spo2": row["spo2"]},
                  "family_state": {"perfusion_recovered_min": row["perfusion_recovered_min"],
                                   "mental_recovered": row["mental_recovered"]}}
        after = wiring.isolated_write(before, value=row["core_crt_s"], arrival=run["arrival"])
        assert wiring.restoration_can_only_restore(before, after) is True, row["minute"]
        assert after["observable"]["crt"] == wiring.displayed(row["core_crt_s"]), row["minute"]
        # Y, sin aislar, ese minuto SÍ movería la compuerta: la medición y la defensa hablan del mismo minuto.
        consequence = wiring.gate_consequence(before, written=row["core_crt_s"])
        assert consequence["the_verdict_changes"] is True, row["minute"]
        checked += 1
    assert checked == 27, checked


def test_i4b_the_restoration_reads_its_delay_from_the_legacy_engine_and_names_what_it_restores():
    import family_engine
    before = {"observable": {"crt": 3.1, "sbp": 104, "spo2": 97},
              "family_state": {"perfusion_recovered_min": 22, "mental_recovered": False}}
    restored = wiring.gate_restoration(before)
    assert restored["perfusion_recovered_min"] == 22 and restored["mental_recovered"] is False
    assert restored["legacy_refill"] == 3.1, "lo que restaura es el relleno HEREDADO de ese minuto"
    assert restored["delay_min"] == family_engine.MENTAL_RECOVERY["delay_min"] == 30, (
        "el retardo se lee del motor, no se copia a mano")
    assert restored["kind"] == grant.ISOLATION_KIND
    # Y los tres campos que la compuerta lee, declarados: si la regla cambiara, esta lista tendría que cambiar con ella.
    assert wiring.GATE_INPUTS == ("sbp", "spo2", "crt")
    assert wiring.GATE_STATE_FIELDS == ("perfusion_recovered_min", "mental_recovered")
    thresholds = set(family_engine.MENTAL_RECOVERY) - {"delay_min"}
    assert set(wiring.GATE_INPUTS) == (thresholds - {"crt_s"}) | {"crt"}, (
        "los campos declarados son los umbrales del motor, con el nombre que la aplicación le da al relleno")


def test_i5_the_physiological_relation_is_kept_and_lives_upstream_in_the_common_core():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.the_core_never_reads_the_refill_for_consciousness()
    assert measured["functions_where_the_core_reads_the_refill_to_decide_consciousness"] == ()
    assert measured["consciousness_functions_examined"] >= 11
    # El control positivo: la misma sonda encuentra las lecturas del relleno, así que su cero no es un cero de sonda rota.
    assert measured["the_positive_control"]["functions_that_do_read_the_refill"] >= 20
    assert measured["the_relation_is_preserved"] is True
    assert dict(grant.GRANT)["mental_status_gate"]["physiological_relation"] == grant.PHYSIOLOGICAL_RELATION


def test_i6_the_shared_upstream_is_live_in_these_patients():
    """Que la relación no es sólo una frase: el origen compartido se mueve y sus dos consecuencias con él."""
    import test_perfusion_grant_analysis as analysis
    measured = analysis.the_shared_upstream_is_live()
    assert len(measured["arms_where_the_shared_upstream_moves"]) == 8
    assert len(measured["arms_where_both_consequences_move_with_it"]) == 8
    # Y en dos de los ocho se mueve el propio nivel de consciencia del núcleo, con la presión.
    assert measured["arms_where_the_core_consciousness_level_moves"] == (
        "gi_bleed_57m|norepinephrine_only", "gi_bleed_57m|untreated")


# == C · la fuente coherente ====================================================================================
def test_c1_the_label_is_derived_from_the_number_the_screen_shows():
    """La pieza que impide heredar el defecto de `TD-648`: la palabra sale del número redondeado, el que se ve."""
    assert wiring.displayed(5.49) == 5.5 and wiring.displayed(5.4449) == 5.4
    # Con 5,49 s el motor heredado muestra «5.5 s» y escribe la palabra de 5,49. Aquí las dos salen de 5,5.
    assert wiring.ladder_labels(5.49)["peripheral_perfusion"] == "impaired"
    assert wiring.ladder_labels(5.5)["peripheral_perfusion"] == "severely impaired"
    far = {"crt": 2, "peripheral_perfusion": "preserved", "extremities": "Warm"}
    assert wiring.coherent_labels(5.49, far)["peripheral_perfusion"] == "severely impaired", (
        "la palabra es la del número MOSTRADO, no la del número interno")


def test_c2_the_full_legacy_derivation_is_reproduced_including_its_hysteresis_band():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.label_derivation()
    # 480 minutos (8 brazos × 60) y la reproducción da las dos etiquetas que el motor escribió en TODOS.
    assert measured["faithful_minutes"] == 480 and measured["unfaithful_minutes"] == 0
    assert measured["the_reproduction_is_faithful"] is True
    # El control negativo: sólo con la escalera —lo que la etapa anterior copió— la reproducción NO es fiel.
    unfaithful = 0
    for key, run in analysis.trajectories().items():
        for row in run["rows"]:
            ladder = wiring.ladder_labels(row["crt"]) or {}
            if (ladder.get("peripheral_perfusion") != row["peripheral_perfusion"]
                    or ladder.get("extremities") != row["extremities"]):
                unfaithful += 1
    assert unfaithful > 0, "si la escalera sola bastara, la banda no haría falta y esto sería un cero"


def test_c3_the_cause_of_td_648_is_decomposed_and_it_is_mostly_not_the_rounding():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.label_derivation()
    assert measured["minutes_where_the_written_word_is_not_its_own_number"] == 52
    assert measured["causes"] == {"rounding_only": 13, "hysteresis_only": 39, "both": 0}
    # El brazo que la etapa anterior midió: 23 de 60, y de ellos 19 son la banda y 4 el redondeo.
    arm = measured["per_arm"]["gi_bleed_57m|untreated"]
    assert len(arm["minutes_where_the_written_word_is_not_its_own_number"]) == 23
    assert arm["causes"] == {"rounding_only": 4, "hysteresis_only": 19, "both": 0}


def test_c4_one_value_feeds_the_number_the_two_labels_and_the_two_hidden_derivations():
    before = {"observable": {"crt": 5.0, "sbp": 88, "spo2": 97, "peripheral_perfusion": "impaired",
                             "extremities": "Cool"},
              "hidden": {"tissue_perfusion": 0.625, "oxygen_delivery": 0.5},
              "family_state": {"perfusion_recovered_min": 0, "mental_recovered": False}}
    after = wiring.isolated_write(before, value=3.42, arrival=ARRIVAL, hemoglobin=9.0)
    observable, hidden = after["observable"], after["hidden"]
    assert observable["crt"] == 3.4
    assert (observable["peripheral_perfusion"], observable["extremities"]) == ("mildly impaired", "Cool")
    expected = wiring.hidden_derivations(3.4, spo2=97, hemoglobin=9.0)
    assert hidden["tissue_perfusion"] == expected["tissue_perfusion"]
    assert hidden["oxygen_delivery"] == expected["oxygen_delivery"]
    assert hidden["tissue_perfusion"] != before["hidden"]["tissue_perfusion"], (
        "la derivación oculta no se queda hablando del número anterior")
    # El control negativo: dejarla con el valor del heredado se niega por su propio nombre.
    stale = {**after, "hidden": {**hidden, "tissue_perfusion": before["hidden"]["tissue_perfusion"]}}
    assert any(item.startswith(wiring.HIDDEN_NOT_REDERIVED)
               for item in wiring.write_problems(before, stale, value=3.42, arrival=ARRIVAL))


def test_c5_a_number_of_one_engine_with_a_label_of_the_other_cannot_happen():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.coherent_source()
    assert measured["minutes_simulated"] == 480 and measured["incoherent_minutes"] == 0
    # En 106 de los 480 minutos las dos palabras difieren de verdad, y en todos ellos la mezcla se rechaza por su
    # nombre. En los demás las palabras coinciden y no hay mezcla que rechazar: eso se dice, no se cuenta como mérito.
    assert measured["minutes_where_a_mixed_pair_is_refused_by_name"] == 106


def test_c6_the_trend_and_the_record_read_the_same_field():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.the_trend_and_the_record_read_the_same_number()
    assert measured["reader_sites"] >= 40
    assert "app.py::learner_vitals_snapshot" in measured["trend_like_sites"]
    assert "app.py::management_state_snapshot" in measured["record_like_sites"]
    assert measured["every_site_counted_is_a_read_of_the_same_field"] is True


# == W · la compuerta de escritura: diez motivos, cada uno solo =================================================
def _well_formed():
    before = {"observable": {"crt": 5.0, "sbp": 88, "spo2": 97, "peripheral_perfusion": "impaired",
                             "extremities": "Cool"},
              "family_state": {"perfusion_recovered_min": 4, "mental_recovered": False}}
    return before, wiring.isolated_write(before, value=4.2, arrival=ARRIVAL)


def _without_the_permanent_three():
    """Los tres motivos permanentes, quitados **sólo** para el control positivo.

    Son: que ninguna concesión nombra el dominio, que los lectores sellados siguen leyendo su propio relleno, y que la
    concesión de la Fase 9 está preparada y no activa. Se quitan a la vez para poder enseñar que cada uno de los demás
    muerde solo; que cada uno de los tres muerde solo se enseña aparte, en `test_w3`.
    """
    return (mock.patch.object(view, "no_authority_names_this_domain", lambda: False),
            mock.patch.object(view, "UNROUTED_CONSEQUENTIAL", ()),
            mock.patch.object(grant, "permits", lambda **kwargs: (True, [])))


def test_w1_the_positive_control_a_well_formed_isolated_write_would_pass():
    before, after = _well_formed()
    first, second, third = _without_the_permanent_three()
    with first, second, third:
        assert wiring.write_problems(before, after, value=4.2, arrival=ARRIVAL) == []
        assert wiring.may_write(before, after, value=4.2, arrival=ARRIVAL) is True, (
            "el control positivo: quitados los tres permanentes, una escritura bien formada y aislada pasaría. Es lo "
            "que hace que los demás motivos sean motivos y no ruido")
    # Y fuera del control positivo, el mismo par se niega: `test_w5` lo comprueba sin ningún parche.
    assert wiring.may_write(before, after, value=4.2, arrival=ARRIVAL) is False


@pytest.mark.parametrize("name", list(wiring.ADDED_BLOCKERS))
def test_w2_each_blocker_this_stage_adds_bites_on_its_own(name):
    before, after = _well_formed()
    patches = _without_the_permanent_three()
    if name == wiring.GRANT_NOT_ACTIVE:
        # Éste se demuestra quitando sólo los otros dos: la concesión preparada se niega sola.
        with patches[0], patches[1]:
            problems = wiring.write_problems(before, after, value=4.2, arrival=ARRIVAL)
        assert [item for item in problems if item.startswith(name)] and len(problems) == 1
        return
    # Cada uno con el caso que **sólo él** atrapa. El de las etiquetas es el que importa aquí: la etapa anterior
    # compara contra la escalera del valor CRUDO, así que una escritura cuya palabra salga de 5,49 s mientras la
    # pantalla muestra 5,5 s le parece bien; es exactamente el defecto de `TD-648` y es este motivo el que lo ve.
    far = {"crt": 2, "peripheral_perfusion": "preserved", "extremities": "Warm"}
    cases = {
        wiring.LABELS_NOT_COHERENT: (
            {**before, "family_state": dict(before["family_state"])},
            {"observable": {**before["observable"], "crt": 5.5, **view.labels_for(5.49)},
             "family_state": dict(before["family_state"])},
            5.49, far),
        wiring.GATE_NOT_ISOLATED: (
            before, {**after, "family_state": {**after["family_state"], "mental_recovered": True}}, 4.2, ARRIVAL),
        wiring.HIDDEN_NOT_REDERIVED: (
            {**before, "hidden": {"tissue_perfusion": 0.625}}, {**after, "hidden": {"tissue_perfusion": 0.625}},
            4.2, ARRIVAL),
    }
    start, broken, written, arrival = cases[name]
    with patches[0], patches[1], patches[2]:
        problems = wiring.write_problems(start, broken, value=written, arrival=arrival)
    assert [item for item in problems if item.startswith(name)], problems
    assert len(problems) == 1, f"{name} tendría que morder solo: {problems}"


def test_w2b_the_two_label_blockers_overlap_on_purpose_and_each_catches_what_the_other_misses():
    """Defensa en profundidad, dicha y no escondida: una etiqueta rancia la ven los dos; la del número sin redondear,
    sólo el de esta capa; y el control positivo de la etapa anterior sigue pasando intacto."""
    before, after = _well_formed()
    stale = {**after, "observable": {**after["observable"], "peripheral_perfusion": "preserved"}}
    first, second, third = _without_the_permanent_three()
    with first, second, third:
        both = wiring.write_problems(before, stale, value=4.2, arrival=ARRIVAL)
    assert any(item.startswith(view.LABELS_NOT_REDERIVED) for item in both)
    assert any(item.startswith(wiring.LABELS_NOT_COHERENT) for item in both)
    # Y el caso del redondeo: la etapa anterior no lo ve, porque compara contra la escalera del valor crudo.
    far = {"crt": 2, "peripheral_perfusion": "preserved", "extremities": "Warm"}
    rounded = {"observable": {**before["observable"], "crt": 5.5, **view.labels_for(5.49)},
               "family_state": dict(before["family_state"])}
    with first, second:
        earlier_only = view.write_problems(before, rounded, value=5.49)
    assert not any(item.startswith(view.LABELS_NOT_REDERIVED) for item in earlier_only), earlier_only
    with first, second, third:
        here = wiring.write_problems(before, rounded, value=5.49, arrival=far)
    assert [item for item in here if item.startswith(wiring.LABELS_NOT_COHERENT)] and len(here) == 1


def test_w3_each_of_the_three_permanent_blockers_bites_on_its_own():
    before, after = _well_formed()
    first, second, third = _without_the_permanent_three()
    with second, third:                       # sólo queda «ninguna concesión nombra el dominio»
        problems = wiring.write_problems(before, after, value=4.2, arrival=ARRIVAL)
    assert problems == [view.NO_GRANT], problems
    with first, third:                        # sólo quedan los lectores sellados
        problems = wiring.write_problems(before, after, value=4.2, arrival=ARRIVAL)
    assert len(problems) == 1 and problems[0].startswith(view.SEALED_READERS), problems
    with first, second:                       # sólo queda la concesión preparada y no activa
        problems = wiring.write_problems(before, after, value=4.2, arrival=ARRIVAL)
    assert len(problems) == 1 and problems[0].startswith(wiring.GRANT_NOT_ACTIVE), problems


def test_w4_the_six_blockers_of_the_earlier_stage_are_composed_and_not_replaced():
    before, _after = _well_formed()
    first, second, third = _without_the_permanent_three()
    with first, second, third:
        outside = {"observable": {**before["observable"], "crt": 4.2, "sbp": 70,
                                  **{name: wiring.coherent_labels(4.2, ARRIVAL)[name]
                                     for name in grant.DERIVED_LABELS}},
                   "family_state": dict(before["family_state"])}
        assert any(item.startswith(view.OUTSIDE_THE_DOMAIN)
                   for item in wiring.write_problems(before, outside, value=4.2, arrival=ARRIVAL))
        low = wiring.isolated_write(before, value=1.4, arrival=ARRIVAL)
        assert any(item.startswith(view.OUTSIDE_THE_CLAMP)
                   for item in wiring.write_problems(before, low, value=1.4, arrival=ARRIVAL))
        bad = {**before, "observable": {**before["observable"], "crt": None}}
        assert any(item.startswith(view.NOT_A_NUMBER)
                   for item in wiring.write_problems(before, bad, value=None, arrival=ARRIVAL))
    # Y la etapa anterior no se tocó: sus seis motivos siguen siendo seis y su control positivo sigue pasando.
    assert len(view.WRITE_BLOCKERS) == 6
    earlier = {"observable": {"crt": 4.2, **view.labels_for(4.2)}, "sim_time": 30}
    with mock.patch.object(view, "no_authority_names_this_domain", lambda: False), \
            mock.patch.object(view, "UNROUTED_CONSEQUENTIAL", ()):
        assert view.write_problems({"observable": {"crt": 5.4}}, earlier, value=4.2) == []


def test_w5_may_write_is_false_today_and_the_gate_never_raises():
    before, after = _well_formed()
    assert wiring.may_write(before, after, value=4.2, arrival=ARRIVAL) is False
    assert view.may_write(before, after, value=4.2) is False
    for junk in (None, 7, "un estado", {"observable": None}, {"observable": {"crt": float("nan")}}, []):
        assert isinstance(wiring.write_problems(junk, junk, value=junk, arrival=ARRIVAL), list)


def test_w6_the_added_blockers_do_not_overlap_the_earlier_six_by_name():
    assert not set(wiring.ADDED_BLOCKERS) & set(view.WRITE_BLOCKERS)
    assert len(set(wiring.ADDED_BLOCKERS) | set(view.WRITE_BLOCKERS)) == 10


# == R · la renuncia a las sucesiones: demostrada, no declarada ==================================================
def test_r1_four_of_the_six_sealed_readers_receive_the_written_value_without_being_edited():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.sealed_readers_receive()
    assert set(measured["readers_that_receive_the_written_value"]) == {
        "family_engine.py::clinical_update", "family_engine.py::current_findings",
        "family_engine.py::examination_finding", "family_engine.py::_perfusion_is_recovered"}
    assert set(measured["readers_that_do_not"]) == {
        "family_engine.py::_surface", "cognitive_generator.py::generate_cognitive_encounter"}


def test_r2_the_renunciation_is_in_order_for_three_of_them_and_out_of_order_for_three():
    import test_perfusion_grant_analysis as analysis
    measured = analysis.sealed_readers_receive()
    assert set(measured["the_renunciation_is_in_order_for"]) == {
        "family_engine.py::clinical_update", "family_engine.py::current_findings",
        "family_engine.py::examination_finding"}
    out_of_order = measured["the_renunciation_is_out_of_order_for"]
    assert set(out_of_order) == {"family_engine.py::_perfusion_is_recovered", "family_engine.py::_surface",
                                 "cognitive_generator.py::generate_cognitive_encounter"}
    assert "aislarlo" in out_of_order["family_engine.py::_perfusion_is_recovered"]
    assert "re-aserción" in out_of_order["family_engine.py::_surface"]


def test_r3_no_sealed_module_was_edited_by_this_stage():
    """Lo que la renuncia significa: que estos módulos están como estaban. Se comprueba sobre el árbol."""
    import subprocess
    sealed = ("family_engine.py", "cognitive_generator.py", "family_parser.py", "active_order_context.py",
              "clinical_cases.py")
    changed = subprocess.run(["git", "diff", "--name-only", "01e61a07", "--", *sealed],
                             cwd=ROOT, capture_output=True, text=True, check=False).stdout.split()
    assert changed == [], changed
    # *[2026-12-30, `TD-764`, FD-A7-20]* La línea de base dejó de servir, y repuntarla NO es aflojarla. `01e61a07` es
    # anterior a la apertura de la SÉPTIMA enmienda, así que desde entonces `clinical_core/` cambia con todo derecho —la
    # enmienda ES ese cambio— y `core == []` afirmaba «nada del núcleo se movió desde antes de la enmienda», que no es lo
    # que esta prueba quiere decir. Lo que quiere decir es que **esta etapa** no editó nada sellado, y eso se comprueba
    # exigiendo que cada ruta que cambió esté **declarada por el linaje** (el `OWN`, la `REVERSAL` y el registro de cada
    # miembro) y que `validation/` siga intacto. Medido hoy: 23 rutas cambiadas, **23 declaradas**, 0 fuera, `validation/`
    # vacío. Sigue mordiendo: un cambio en el núcleo que el linaje no declare hace fallar la prueba nombrándolo, y el
    # control positivo está en `test_r3b`.
    # *[2026-12-31, `TD-891`: SEGUNDA adaptación declarada, por la misma razón y tampoco aflojando. Meter
    # `docs/revision` en la misma bolsa que `clinical_core` exigía que el LINAJE declarara cada registro sellado, y el
    # linaje sólo declara los suyos. Pero la regla de la casa para ese directorio no es «no cambia»: es que **sólo
    # puede crecer** -- un registro generado es inmutable y una representación nueva es un sucesor --, de modo que un
    # registro AÑADIDO no es una edición de nada. Medido hoy desde `01e61a07`: 7 registros añadidos, 0 borrados, y 4
    # modificados, de los cuales `PHASE2_AMENDMENT_7.json` lo declara el linaje, `HISTORICAL_RECORD_INDEX.json` es el
    # índice -- que por contrato se recomputa cuando el directorio crece, y cuya integridad la comprueba
    # `historical_records.index_problems()` -- y los otros dos (`PAQUETE_REGRESO_2026-12-27.md` y
    # `RUNBOOK_DESPLIEGUE_DEMO_ESTABLE.md`) NO son registros sellados: no están en el índice, son documentos que viven
    # en esa carpeta. La prueba pasa a medir eso, que es lo que de verdad protege, y SIGUE MORDIENDO en las tres
    # direcciones: un borrado, la modificación de un registro INDEXADO que el linaje no declare, o cualquier cambio en
    # `clinical_core` o `validation` fuera del linaje la ponen roja nombrando la ruta.]*
    core = subprocess.run(["git", "diff", "--name-only", "01e61a07", "--", "clinical_core", "validation"],
                          cwd=ROOT, capture_output=True, text=True, check=False).stdout.split()
    assert [path for path in core if path.startswith("validation")] == [], core
    assert sorted(set(core) - _declared_by_the_core_lineage()) == [], sorted(set(core) - _declared_by_the_core_lineage())
    assert sorted(_sealed_records_touched_outside_the_contract()) == []


def _sealed_records_touched_outside_the_contract() -> set:
    """Lo que `docs/revision/` sí prohíbe: borrar un registro, o MODIFICAR uno indexado que el linaje no declare.

    Añadir no es editar -- el directorio sólo crece -- y el índice se recomputa por contrato cuando crece.
    """
    import json
    import subprocess
    estados = subprocess.run(["git", "diff", "--name-status", "01e61a07", "--", "docs/revision"],
                             cwd=ROOT, capture_output=True, text=True, check=False).stdout.split("\n")
    indexados = set(json.loads((ROOT / "docs/revision/HISTORICAL_RECORD_INDEX.json").read_text(
        encoding="utf-8"))["records"])
    declarados = _declared_by_the_core_lineage()
    fuera = set()
    for fila in estados:
        if not fila.strip():
            continue
        estado, _, ruta = fila.partition("\t")
        ruta = ruta.strip()
        if not ruta:
            continue
        if estado.startswith("D") or estado.startswith("R"):
            fuera.add(f"{estado}:{ruta}")                      # un registro sellado nunca se borra ni se renombra
        elif estado.startswith("M") and ruta.rsplit("/", 1)[-1] in indexados and ruta not in declarados:
            if ruta.rsplit("/", 1)[-1] != "HISTORICAL_RECORD_INDEX.json":
                fuera.add(f"{estado}:{ruta}")
    return fuera


def _declared_by_the_core_lineage() -> set:
    """Toda ruta que algún miembro del linaje declara: sus archivos propios, su tabla de reversión y su registro."""
    import importlib
    import runtime_shadow as rs
    declared = set()
    for member in rs.CORE_LINEAGE:
        if member.record:
            declared.add(member.record)
        if member.reversal:
            stage = importlib.import_module(member.reversal)
            declared |= set(getattr(stage, "OWN", ())) | set(getattr(stage, "REVERSAL", {}))
    assert declared, "un linaje que no declara nada no es una línea de base: falla cerrado"
    return declared


def test_r3b_control_positivo_un_cambio_del_nucleo_que_el_linaje_NO_declara_hace_fallar_la_renuncia():
    """*[2026-12-30, `TD-764`]* El control de la guarda de arriba, sin tocar el árbol: se le quita al conjunto declarado
    una ruta que SÍ cambió, y la comprobación tiene que señalarla. Si no señalara, la guarda no estaría mordiendo."""
    import subprocess
    core = subprocess.run(["git", "diff", "--name-only", "01e61a07", "--", "clinical_core", "validation"],
                          cwd=ROOT, capture_output=True, text=True, check=False).stdout.split()
    assert core, "sin rutas cambiadas el control no mide nada"
    declared = _declared_by_the_core_lineage()
    intruso = sorted(set(core) & declared)[0]
    assert sorted(set(core) - (declared - {intruso})) == [intruso]


# == E · el sobre: lo que esta etapa no hace ====================================================================
def test_e1_no_application_module_imports_this_stage():
    for path in sorted(ROOT.glob("*.py")):
        if path.name.startswith("test_"):
            continue
        text = path.read_text(encoding="utf-8")
        assert "perfusion_view.grant" not in text and "perfusion_view import grant" not in text, path.name
        assert "perfusion_view.wiring" not in text and "perfusion_view import wiring" not in text, path.name
        assert "test_perfusion_grant" not in text, path.name


def test_e2_the_stage_calls_no_ai_touches_no_network_and_reads_no_clock():
    for name in ("perfusion_view/grant.py", "perfusion_view/wiring.py", "test_perfusion_grant_analysis.py"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for token in ("anthropic", "openai", "ai_interpreter", "requests.", "urllib", "socket",
                      "random.", "datetime.now", "time.time"):
            assert token not in text, f"{name}: {token}"


def test_e3_the_census_of_application_root_modules_does_not_move():
    import test_physiology_provenance as provenance
    # Esta etapa añade DOS piezas y las dos son submódulos de `perfusion_view/`, no módulos raíz: el censo compartido
    # se queda en 370 a propósito. El arnés de medición es `test_*` y tampoco cuenta.
    assert provenance.reader_census()["application_root_modules"] == 370
    assert (ROOT / "perfusion_view" / "grant.py").is_file()
    assert (ROOT / "perfusion_view" / "wiring.py").is_file()
    assert not (ROOT / "runtime_perfusion_grant.py").exists()


def test_e4_nothing_of_this_stage_claims_an_authority_it_does_not_have():
    assert view.COMMON_VIEW_READERS == frozenset()
    assert view.UNROUTED_DOMAIN_READERS_REMAIN is True
    assert grant.LIVE_GRANT["status"] != grant.STATUS_ACTIVE
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert len(grant.what_this_grant_does_not_do()) == 6
    assert len(wiring.what_this_wiring_does_not_do()) == 6
    import test_perfusion_grant_analysis as analysis
    assert analysis.problems() == []


def test_e5_the_provenance_of_every_magnitude_this_stage_copies_is_declared():
    """Ni un corte, ni una banda, ni una fórmula se presenta como propia: todas vienen del motor heredado."""
    text = (ROOT / "perfusion_view" / "wiring.py").read_text(encoding="utf-8")
    assert "family_engine._surface" in wiring.HYSTERESIS_PROVENANCE
    assert "no está validada clínicamente" in wiring.HYSTERESIS_PROVENANCE
    assert "copiadas verbatim de `family_engine._surface`" in text
    assert wiring.HYSTERESIS_S == 0.75
    assert "no_magnitude_was_chosen_here" in str(dict(grant.GRANT)["perfusion_snapshot"])
    assert dict(grant.GRANT)["perfusion_snapshot"]["id"] == grant.PERFUSION_SNAPSHOT_UNSET
