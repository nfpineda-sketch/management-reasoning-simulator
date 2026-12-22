"""FD-CASES: que la familia que sigue está ELEGIDA POR MEDICIÓN, que las trayectorias están JUGADAS y que ninguna
compuerta de este trabajo es una frase.

QUÉ PROTEGE, con un control por cada cosa:

* el documento publicado es exactamente lo que el código genera, la comparación no es vacía y dos corridas dan los
  mismos bytes;
* la recomendación se **deriva** de las compuertas: si la medición dejara otra familia, la prueba falla en vez de
  que el documento describa una familia que la medición no recomienda;
* la compuerta de la secuencia única es una **excepción** y muerde en las dos direcciones: con familias reales y con
  un inventario de prueba;
* el horizonte está medido contra esperar sin intervenir, sin umbral, y una intervención que no se muestra queda
  dicha así y no arreglada;
* los nueve caminos se corrieron sobre los **dos** casos, cada paso que no ocurrió está declarado con su condición y
  ningún curso repetido queda sin decir -- que es el defecto que halló la revisión preliminar de E4;
* los cinco invariantes nuevos **muerden** cuando el mecanismo se rompe, ninguno impone una presentación clínica, y
  la requalificación de un hallazgo heredado sólo alcanza al invariante cuya premisa necesita una autoridad;
* ninguna autoridad se abre, ninguna bandera queda puesta y no hay IA, azar ni reloj en ninguna ruta.
"""
import json
import os
import pathlib
import re

import pytest

import development_trajectory as dt
import test_case_opportunity_blueprint_analysis as bp
import test_case_trajectories as tct
import test_next_family_analysis as nf

ROOT = pathlib.Path(__file__).resolve().parent
MEASURED = nf.measured()
TABLE = MEASURED["families"]
SET = MEASURED["trajectories"]

#: La huella de lo medido. Fijada aquí: si una medición cambia, esta prueba falla y hay que mirar qué cambió.
PINNED_FINGERPRINT = "a84c5b00940b2ce125de12ac50cc71db286453cc827b0b02bc28b3368648034a"


def _room(minute: int, **visible) -> dict:
    """Un minuto con una lectura de la sala, que es la entrada mínima de los invariantes de esta familia."""
    return {"minute": int(minute), "observables": {}, "mechanism": {}, "state": {"blood": {}, "aux": {}},
            "overlay": None, "legacy": {"minute": int(minute), "visible": dict(visible), "inconsistencies": []}}


def _trajectory(minutes: list, **more) -> dict:
    body = {"layer_version": dt.LAYER_VERSION, "case_id": "opioid_35m", "path_id": "X", "variables": [],
            "minutes": minutes, "interventions": [], "steps_given": [], "decision_points": [],
            "horizon_min": minutes[-1]["minute"] if minutes else 0, "arrival": {}, "terminal_at_minute": None,
            "not_reached": [], "steps_not_given": 0, "executed_order_classes": []}
    body.update(more)
    return body


# -- A · el documento --------------------------------------------------------------------------------------------
def test_a1_the_published_document_is_exactly_what_the_code_generates():
    published = (ROOT / nf.DOCUMENT).read_text(encoding="utf-8")
    assert published == nf.render_all(), "el documento publicado no es el que genera render_all()"


def test_a1_control_the_comparison_is_not_vacuous_the_document_carries_the_measured_values():
    published = (ROOT / nf.DOCUMENT).read_text(encoding="utf-8")
    recommended = MEASURED["recommendation"]["recommended_family"]
    assert f"`{recommended}`" in published
    scope = MEASURED["horizons"]["cases"][0]["scope"]["scope_reached_minute"]
    assert f"minuto {scope}" in published
    for family in TABLE["rows"]:
        assert f"`{family['family']}`" in published, f"{family['family']} no sale en el documento"
    assert str(MEASURED["summary"]["divergences"]) in published


def test_a2_the_fingerprint_is_pinned_and_measures_only_what_the_document_shows():
    assert nf.measurement_fingerprint(MEASURED) == PINNED_FINGERPRINT


def test_a2_control_a_changed_measurement_changes_the_fingerprint():
    changed = json.loads(json.dumps(MEASURED, default=str))
    changed["families"]["rows"][0]["best_arrival_distinct_courses"] += 1
    assert nf.measurement_fingerprint(changed) != PINNED_FINGERPRINT


def test_a3_two_renders_give_the_same_bytes():
    assert nf.render_all() == nf.render_all(), "el documento no es determinista"


# -- B · la elección de la familia -------------------------------------------------------------------------------
def test_b1_the_twelve_families_are_measured_and_every_column_names_its_source():
    import clinical_cases
    assert [row["family"] for row in TABLE["rows"]] == sorted(clinical_cases.FAMILIES)
    assert len(TABLE["rows"]) == 12
    for row in TABLE["rows"]:
        assert set(row["supported"]) <= set(nf.engine()["interventions"])
        assert len(row["horizons"]) == len(row["supported"])
        for horizon in row["horizons"]:
            assert horizon["first_divergence_minute"] is None or horizon["first_divergence_minute"] > 0
    assert set(nf.COLUMN_SOURCE) >= {"supported", "with_a_modelled_time_course", "horizon",
                                     "common_core_runs_here", "blueprint_cells_that_would_flip"}


def test_b2_the_recommendation_is_derived_from_the_gates_and_not_written():
    rec = MEASURED["recommendation"]
    assert rec["recommended_family"] == rec["gates"][-1]["after"][0]
    assert rec["recommended_family"] == nf.TRAJECTORY_FAMILY, (
        "las trayectorias están escritas para otra familia que la que la medición recomienda")
    assert rec["the_only_one_left"] and rec["surviving"] == [nf.TRAJECTORY_FAMILY]
    assert rec["faculty_decides"] == nf.FACULTY_DECIDES


def test_b2_control_another_table_gives_another_recommendation():
    """Si otra familia corriera en la sombra y no tuviera trayectorias, la recomendación sería otra: la función
    decide con la tabla, no con una constante."""
    changed = json.loads(json.dumps(TABLE, default=str))
    for row in changed["rows"]:
        if row["family"] == "asthma":
            row["common_core_runs_here"] = True
            row["interventions_with_a_reassessable_horizon"] = ["a", "b", "c"]
    again = nf.recommendation(table=changed)
    assert again["recommended_family"] == "asthma" and not again["the_only_one_left"]


def test_b3_the_blueprint_criterion_is_the_same_for_every_family_and_separates_nobody():
    cells = TABLE["blueprint_cells"]
    assert cells["totals"]["incomplete"] == 121 and cells["totals"]["complete"] == 11
    assert sorted(set(cells["per_family"].values())) == [11]
    assert len(cells["per_family"]) == 11 and "gi_bleed" not in cells["per_family"]


def test_b4_run_and_reviewed_is_not_the_same_as_run_and_not_reviewed():
    already = TABLE["already_run"]
    assert set(already["run_and_reviewed"]) == {"gi_bleed"}
    assert set(already["run_and_not_reviewed_by_faculty"]) == {"pulmonary_edema", "bradycardia"}
    for body in already["run_and_not_reviewed_by_faculty"].values():
        assert body["state"] == tct.PROPOSED and body["paths"] >= 1
    absorbed = already["run_and_reviewed"]["gi_bleed"]["also_run_without_review"]
    assert absorbed and absorbed["paths"] >= 1, (
        "la hemorragia digestiva tiene trayectorias sin revisar además de sus diez caminos, y hay que decirlo")


def test_b4_control_a_family_with_unreviewed_trajectories_is_still_an_incomplete_blueprint():
    """El control de que no se cambió en silencio lo que la compuerta de los planos significa."""
    import curricular_registry as registry
    found = bp.blueprint(registry.emergency_medicine(), "R1-04", family="pulmonary_edema")
    assert found["state"] == bp.INCOMPLETE
    assert found["alternative_trajectories"]["state"] == bp.ALTERNATIVES_POSSIBLE


# -- C · la compuerta de la secuencia única, en las dos direcciones ------------------------------------------------
def test_c1_the_gate_refuses_real_families_and_says_why():
    gate = MEASURED["single_sequence_gate"]
    refused = {row["family"] for row in gate["refused_families"]}
    assert refused == {"acs", "hypoglycemia", "pulmonary_embolism", "renal_colic"}
    for row in gate["refused_families"]:
        assert row["best_arrival_distinct_courses"] < nf.MINIMUM_DISTINGUISHABLE_MANAGEMENTS
        assert "una sola secuencia observable" in row["refusal"]


def test_c1_control_the_gate_does_not_refuse_what_it_should_not_and_the_probe_measures_both_ways():
    gate = MEASURED["single_sequence_gate"]
    for row in gate["allowed_families"]:
        assert row["best_arrival_distinct_courses"] >= nf.MINIMUM_DISTINGUISHABLE_MANAGEMENTS
    assert gate["probe"]["refused_with_none"]["refused"] is True
    assert gate["probe"]["refused_with_one"]["refused"] is True
    assert gate["probe"]["not_refused_with_two"]["refused"] is False


def test_c2_the_gate_is_an_exception_and_not_a_note():
    with pytest.raises(nf.SingleObservableSequenceRefused):
        nf.distinguishable_managements("acs")


def test_c2_control_the_recommended_family_passes_the_same_gate():
    found = nf.distinguishable_managements(nf.TRAJECTORY_FAMILY)
    assert found["best_arrival_distinct_courses"] >= nf.MINIMUM_DISTINGUISHABLE_MANAGEMENTS


def test_c3_the_other_gate_stays_where_it_is_and_still_refuses_no_real_family():
    import curricular_registry as registry
    coverage = bp.coverage(registry.emergency_medicine())
    assert coverage["totals"]["refused_for_a_single_sequence"] == 0
    assert MEASURED["single_sequence_gate"]["the_other_gate"]["real_families_it_refuses"] == 0


# -- D · el horizonte --------------------------------------------------------------------------------------------
def test_d1_every_row_of_the_horizon_is_read_by_the_encounter_as_the_class_it_names():
    for case in MEASURED["horizons"]["cases"]:
        for row in case["interventions"]:
            expected, _why = nf.READS_AS_ANOTHER_CLASS.get(row["class"], (row["class"], None))
            assert row["read_as"] == expected


def test_d1_control_an_order_the_reader_reads_as_another_class_fails_loudly():
    """Si el texto de una fila se leyera como otra clase, la medición falla en vez de publicar la fila."""
    saved = dict(nf.ORDER_TEXT)
    try:
        nf.ORDER_TEXT["naloxone"] = "Start bag-mask ventilation."
        with pytest.raises(nf.NextFamilyError) as problem:
            nf.horizon_row("opioid_35m", "naloxone")
        assert "no se lee como" in str(problem.value)
    finally:
        nf.ORDER_TEXT.clear()
        nf.ORDER_TEXT.update(saved)


def test_d2_the_verdict_follows_the_first_divergence_and_the_readings_after_it():
    for case in MEASURED["horizons"]["cases"]:
        for row in case["interventions"]:
            if row["first_divergence_minute"] is None:
                assert row["verdict"] == "SHOWS_NOTHING_WITHIN_THE_MEASURED_SCOPE" and not row["fields_that_diverge"]
            elif row["readings_after_the_first_divergence"]:
                assert row["verdict"] == "SHOWS_AND_CAN_BE_REASSESSED"
            else:
                assert row["verdict"] == "SHOWS_ONLY_AT_THE_LAST_READING"


def test_d3_an_intervention_that_shows_nothing_is_named_and_not_fixed():
    """El cristaloide no se separa de esperar en esta familia: se dice, y su serie ES la de esperar."""
    nothing = {row["class"] for case in MEASURED["horizons"]["cases"] for row in case["interventions"]
               if row["verdict"] == "SHOWS_NOTHING_WITHIN_THE_MEASURED_SCOPE"}
    assert "fluid" in nothing
    control = tct.waiting_series("opioid_35m")
    with_it = tct.intervention_series("opioid_35m", f"{nf.ORDER_TEXT['fluid']} {tct.WAITING_TEXT}")
    shared = sorted(set(control) & set(with_it))
    fields = set(control[shared[0]]) & set(with_it[shared[0]])
    assert all(control[minute][field] == with_it[minute][field] for minute in shared for field in fields)


def test_d4_the_measured_scope_is_read_from_the_encounter_and_not_asserted():
    for case in MEASURED["horizons"]["cases"]:
        scope = case["scope"]
        assert scope["the_scope_is_shorter_than_asked"] is True
        assert scope["scope_reached_minute"] < scope["scope_asked_minute"]
        assert scope["fates_of_those_turns"] == ["TERMINAL_NOT_EXECUTABLE"]
        assert "resuscitation_not_modelled" in scope["limitations_the_encounter_named"]
        for row in case["interventions"]:
            assert row["measured_scope_minute"] == scope["scope_reached_minute"]


def test_d4_control_what_is_beyond_the_scope_has_no_control_to_compare_with():
    beyond = [row for case in MEASURED["horizons"]["cases"] for row in case["interventions"]
              if row["minutes_with_no_control_to_compare"]]
    assert beyond, "si nada quedara fuera del control, esta medición no diría nada"
    for row in beyond:
        assert min(row["minutes_with_no_control_to_compare"]) > row["measured_scope_minute"]


# -- E · las trayectorias ----------------------------------------------------------------------------------------
def test_e1_the_nine_paths_ran_on_both_cases():
    assert len(SET["items"]) == len(nf.PATH_IDS) * len(nf.TRAJECTORY_CASES) == 18
    for case_id in nf.TRAJECTORY_CASES:
        for path_id in nf.PATH_IDS:
            item = next(row for row in SET["items"] if row["scenario_id"] == f"{case_id}:{path_id}")
            assert item["picture"]["minutes"], "una trayectoria sin minutos no es una trayectoria"
            assert item["picture"]["decision_points"]


def test_e1_control_every_step_the_plan_did_not_take_is_declared_with_its_condition():
    """El defecto de E4, hecho propiedad del registro: un paso que no ocurrió se declara, con sus palabras."""
    declared = [item for item in SET["items"] if item["picture"]["not_reached"]]
    assert declared, "si ningún camino tuviera un paso no alcanzado, este control no mediría nada"
    for item in declared:
        assert len(item["picture"]["not_reached"]) == item["picture"]["steps_not_given"]
        for row in item["picture"]["not_reached"]:
            assert row["order"] and row["condition"] and row["why"]
            assert "nunca se dio" in row["why"] or "nunca se alcanzó" in row["why"]


def test_e2_the_same_state_condition_falls_on_a_different_minute_in_each_case():
    minutes = {}
    for case_id in nf.TRAJECTORY_CASES:
        played = nf.run_path(case_id, "E")
        conditional = [step for step in played["given"] if step["when"][0] != "at"]
        assert len(conditional) == 1, "el paso condicional de E no se dio"
        minutes[case_id] = conditional[0]["minute"]
    assert len(set(minutes.values())) == 2, f"la misma condición cayó en el mismo minuto en los dos casos: {minutes}"


def test_e3_no_authority_is_open_and_no_flag_is_left_behind():
    import runtime_authority as ra
    import runtime_shadow as rs
    before = {name: os.environ.get(name) for name in
              (rs.FLAG, ra.AUTHORITY_FLAG, ra.ENVIRONMENT_FLAG, ra.SNAPSHOT_FLAG, ra.TONE_FLAG)}
    run = nf.ShadowEncounter("opioid_35m")
    run.order("Reassess in 10 minutes.")
    after = {name: os.environ.get(name) for name in before}
    assert after == before, "el runner dejó una bandera puesta en el proceso"
    assert MEASURED["runtime_authority"]["common_core_runtime_authority"] is False
    assert run.env == {rs.FLAG: rs.MODE_SHADOW_COMPARE}, "el runner pone más banderas que la de la sombra"
    assert not tct.certified_domain("opioid_35m")["case_is_in_the_grant"]


def test_e4_the_whole_picture_comes_from_the_core_through_the_single_replay_primitive():
    import runtime_shadow_families as rsf
    assert nf._replay() is rsf._replay_trajectory
    picture = nf.whole_picture("opioid_35m", "A")
    assert len(picture["minutes"]) == picture["horizon_min"] >= 60
    first = picture["minutes"][0]
    assert set(first["state"]) >= {"V", "D", "blood", "aux"}, "la capa no leyó el estado del núcleo"
    assert first["observables"].get("hb") is not None


def test_e5_two_plans_with_different_orders_do_not_record_the_same_course_in_silence():
    cross = SET["cross_trajectory"]
    assert cross["violations"] == 0, cross["findings"][:3]
    repeats = {row["scenario_id"]: row["repeats"] for row in cross["declared_repeats"]}
    assert repeats == {"opioid_35m:K": "opioid_35m:B", "opioid_67f:K": "opioid_67f:B"}, (
        "el curso repetido que el paso no alcanzado produce tiene que estar declarado")
    for scenario in repeats:
        item = next(row for row in SET["items"] if row["scenario_id"] == scenario)
        assert item["picture"]["not_reached"], "un curso repetido sin un paso no alcanzado sería otra cosa"


def test_e5_control_an_undeclared_repeat_is_a_violation():
    items = [dict(item, same_course_as=None) for item in SET["items"]]
    found = nf.cross_trajectory_checks(items)
    assert found["violations"] >= 2
    assert any("no lo dice" in row["detail"] for row in found["findings"])


# -- F · los invariantes -----------------------------------------------------------------------------------------
def test_f1_the_added_invariants_find_nothing_in_the_eighteen_trajectories():
    for item in SET["items"]:
        assert item["coherence"]["added_here"]["violations"] == 0, item["coherence"]["added_here"]["findings"]
        assert item["coherence"]["added_here"]["checks_that_could_not_run"] == []


@pytest.mark.parametrize("name,trajectory", [
    ("drive_rises_only_after_an_order_acted",
     _trajectory([_room(10, respiratory_rate=20, spo2=80, consciousness="Obtunded")],
                 arrival={"respiratory_rate": 6, "spo2": 80})),
    ("saturation_rises_only_after_an_oxygenating_order",
     _trajectory([_room(10, respiratory_rate=6, spo2=99, consciousness="Obtunded")],
                 arrival={"respiratory_rate": 6, "spo2": 80})),
    ("consciousness_and_the_drive_move_together",
     _trajectory([_room(10, respiratory_rate=12, consciousness="Obtunded"),
                  _room(20, respiratory_rate=6, consciousness="Alert")], arrival={"respiratory_rate": 12})),
    ("a_reversal_does_not_come_back_by_itself",
     _trajectory([_room(10, respiratory_rate=14), _room(20, respiratory_rate=8), _room(30, respiratory_rate=14)],
                 arrival={"respiratory_rate": 6},
                 interventions=[{"minute": 0, "until_minute": 10, "class": "naloxone", "order": "naloxone"}])),
    ("an_untreated_poisoning_does_not_improve_by_itself",
     _trajectory([_room(10, respiratory_rate=6, spo2=80), _room(20, respiratory_rate=6, spo2=90)],
                 arrival={"respiratory_rate": 6, "spo2": 80})),
])
def test_f1_control_each_added_invariant_bites_when_its_mechanism_is_broken(name, trajectory):
    check = next(item for item in nf.ADDED_CHECKS if item.name == name)
    findings = check.run(trajectory)
    assert [item.kind for item in findings] == [nf.VIOLATION], f"{name} no mordió: {findings}"


def test_f2_the_eleven_inherited_invariants_run_unchanged_and_the_silent_ones_are_named():
    assert len(dt.CHECKS) == 11
    silence = SET["inherited_silence"]
    assert silence["inherited"] == list(dt.CHECK_NAMES)
    assert set(silence["said_nothing_here"]) >= {"loss_is_not_undone", "haemoglobin_follows_red_cells_and_volume",
                                                 "source_control_is_recorded"}
    assert set(silence["spoke"]) == {"cross_engine_divergence", "common_variables_respond",
                                     "one_source_for_each_variable"}


def test_f3_the_requalification_only_reaches_the_invariant_whose_premise_needs_an_authority():
    requalified = [row for item in SET["items"] for row in item["requalified"]]
    assert requalified, "si nada se requalificara, este control no mediría nada"
    for row in requalified:
        assert row["finding"]["check"] in nf.PREMISE_NEEDS_AN_AUTHORITY
        assert row["the_case_is_in_a_grant"] is False
        assert row["cause"] in nf.REQUALIFIED_CAUSE
    summary = MEASURED["summary"]
    assert summary["violations_as_the_inherited_layer_counts_them"] == len(requalified)
    assert summary["violations_after_requalification"] == 0


def test_f3_control_inside_the_grant_nothing_is_requalified():
    """La requalificación se decide con la concesión LEÍDA: dentro de ella, el mismo hallazgo no se requalifica."""
    trajectory = _trajectory([_room(10, sbp=80)], case_id="gi_bleed_57m")
    inherited = {"findings": [{"check": "one_source_for_each_variable", "kind": nf.VIOLATION, "minute": 10,
                               "detail": "sbp: el núcleo dice 100 y la sala muestra 80"}]}
    assert nf.requalified_findings(trajectory, inherited) == []
    outside = dict(trajectory, case_id="opioid_35m")
    assert len(nf.requalified_findings(outside, inherited)) == 1


def test_f4_no_invariant_imposes_a_clinical_presentation():
    """Un paciente alerta con una presión baja y un relleno lento no viola nada: los invariantes protegen
    mecanismos, no presentaciones."""
    trajectory = _trajectory(
        [_room(10, sbp=78, dbp=44, map=55, respiratory_rate=6, spo2=92, crt_s=4.0, consciousness="Alert",
               pulse_present=True, rhythm="sinus"),
         _room(20, sbp=76, dbp=43, map=54, respiratory_rate=6, spo2=92, crt_s=4.2, consciousness="Alert",
               pulse_present=True, rhythm="sinus")],
        arrival={"respiratory_rate": 6, "spo2": 92},
        interventions=[{"minute": 0, "until_minute": 10, "class": "bag_mask", "order": "bag-mask"}])
    found = nf.coherence(trajectory)
    assert found["added_here"]["violations"] == 0, found["added_here"]["findings"]
    assert found["inherited"]["violations"] == 0, found["inherited"]["findings"]


# -- G · las guardas ---------------------------------------------------------------------------------------------
#: Los nombres de proveedor y de módulo de IA se arman por partes A PROPÓSITO: escritos enteros, el propio archivo
#: que los busca contendría lo que busca y el control se buscaría a sí mismo.
_AI_NAMES = ("anthro" + "pic", "open" + "ai", "ai_" + "interpreter", "l" + "lm")


def test_g1_there_is_no_ai_no_randomness_and_no_clock_in_this_line():
    for name in ("test_next_family_analysis.py", "test_next_family_opportunity.py"):
        source = (ROOT / name).read_text(encoding="utf-8")
        assert not re.search(r"\bimport random\b|\brandom\.", source), f"{name} usa azar"
        assert not re.search(r"\bimport time\b|datetime\.now|time\.time", source), f"{name} usa el reloj"
        assert not re.search("|".join(_AI_NAMES), source, re.I), f"{name} nombra un modelo"
    assert MEASURED["deterministic"] == {"model_calls": 0, "random": False, "clock": False}


def test_g1_control_the_scan_would_catch_it():
    for word in _AI_NAMES:
        assert re.search("|".join(_AI_NAMES), f"import {word}", re.I)
    assert re.search(r"\bimport random\b|\brandom\.", "import " + "random")   # la sonda se arma por partes por lo mismo


def test_g2_this_line_does_not_touch_the_core_the_reader_or_a_sealed_record():
    source = (ROOT / "test_next_family_analysis.py").read_text(encoding="utf-8")
    assert "clinical_core" not in re.sub(r"#.*|\"\"\".*?\"\"\"", "", source, flags=re.S), (
        "el módulo importa o nombra el núcleo fuera de sus comentarios")
    written = re.findall(r"write_text\(", source)
    assert len(written) == 1, "el módulo escribe más de un archivo"
    assert nf.DOCUMENT.startswith("docs/") and "revision" not in nf.DOCUMENT


def test_g3_every_value_the_document_shows_has_a_word_in_spanish():
    for family in TABLE["rows"]:
        assert family["family"] in nf.FAMILY_LABEL
    assert set(nf.CATEGORY_LABEL) == set(nf.CATEGORIES)
    for path in nf.PATHS.values():
        assert path.category in nf.CATEGORIES
    for case in MEASURED["horizons"]["cases"]:
        for row in case["interventions"]:
            assert row["class"] in nf.CLASS_LABEL
            assert row["verdict"] in nf.VERDICT_LABEL


def test_g3_control_a_missing_word_fails_loudly():
    with pytest.raises(nf.NextFamilyError):
        nf.classes_text(["a_class_nobody_named"])
    with pytest.raises(nf.NextFamilyError):
        nf._value("A value nobody named")
