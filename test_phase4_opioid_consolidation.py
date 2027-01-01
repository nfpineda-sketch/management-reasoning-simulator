"""Las pruebas de la consolidación de la intoxicación por opioides, con sus controles.

El paquete de revisión se comprueba por lo que es —sellado, fijado por el índice, bien formado— y por lo que **no**
es: ninguna persona docente lo ha revisado y no está cableado a ninguna pantalla. Cada compuerta se prueba en las
dos direcciones.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

import historical_records as hr
import test_opioid_review_set as ors
import test_opioid_successor_analysis as osr

ROOT = Path(__file__).resolve().parent

#: La huella de la consolidación, fijada.
PINNED_FINGERPRINT = "fd6e48eaaebda5b312baab3621449a990c3d3753f328fdad2f800972cc14198d"


@pytest.fixture(scope="module")
def loaded():
    return ors.load_set()


@pytest.fixture(scope="module")
def found():
    return ors.consolidation()


# -- A · el registro almacenado --------------------------------------------------------------------------------
def test_a1_the_stored_set_loads_without_a_single_problem(loaded):
    assert loaded["problems"] == [] and loaded["ok"] is True
    assert len(loaded["items"]) == 18
    assert sorted(loaded["items"]) == sorted(f"{case}:{path}" for case in ors.CASES
                                             for path in loaded["record"]["paths"])


def test_a2_the_record_is_sealed_and_pinned_by_the_index(loaded):
    record = loaded["record"]
    assert hr.record_problems(record) == []
    assert hr.index_problems(ROOT) == []
    entry = hr.load_index(ROOT)["records"][ors.SET_PATH.name]
    assert entry["class"] == hr.VERSIONED and entry["record_id"] == ors.SET_ID
    assert entry["record_digest"] == record["record_digest"] == ors.pinned_digest()
    assert entry["file_sha256"] == hr.file_sha256(ors.SET_PATH)


def test_a3_a_regeneration_equals_the_current_representation_and_differs_from_the_predecessor_in_one_field(loaded):
    """La regla del contrato, con la condición de la vista previa declarada en vez de escondida.

    *[2026-12-31, `TD-2254`]* Esta prueba estaba **roja a propósito** y lo que decía era correcto: bajo el **mismo**
    código generador y la **misma** condición de la compuerta, el registro publicado ya no es el que `build()` produce.
    Lo medido: difiere en **un solo campo de contenido** —`summary.shadow_failures[0]`, el mensaje con que la compuerta
    de linaje se niega, que nombra `PHASE2_AMENDMENT_8` donde el registro sellado nombra `PHASE2_AMENDMENT_5`— y de ahí
    salen las otras dos rutas, que son consecuencias de digesto. **Las dieciocho trayectorias no se movieron.**

    El mandato del 2026-12-31 autoriza sellar el sucesor, y la forma de la prueba **no se afloja**: se sigue exigiendo
    igualdad exacta bajo el mismo código y la misma condición, sólo que contra la representación que ese código
    produce de verdad, que es el sucesor. Y se **añade** lo que antes no se comprobaba: que el antecesor siga byte a
    byte, que el sucesor lo nombre por su digesto de archivo, y que la diferencia esté acotada a **ese único campo**.
    """
    record = loaded["record"]
    if not hr.same_generating_code(record, ors.generating_code()):
        pytest.skip("otro código generador: una regeneración sería un registro sucesor, no una comparación")
    successor = osr.current_record()
    same_condition = (record["generated_under"]["the_lineage_gate_refused_the_active_core"]
                      == ors.current_condition())
    if same_condition:
        # la igualdad exacta, contra la representación VIGENTE
        assert ors.regeneration_difference(successor, osr.build_successor()) == []
        # y la diferencia con el antecesor, acotada al único campo que la compuerta decide
        medido = successor["succession"]["measured_differences"]
        assert medido["fields_that_differ"] == 1 and medido["by_section"] == {"summary": 1}
        assert [fila["path"] for fila in medido["every_field_that_differs"]] == ["/summary/shadow_failures[0]"]
        mecanismo = successor["succession"]["mechanisms_or_anchors_that_changed"][0]
        assert mecanismo["the_eighteen_trajectories_are_identical"] is True
        assert mecanismo["no_clinical_quantity_changed"] is True
    else:
        # `TD-2410`, segunda causa: la bandera de la vista previa se **lee** de la regeneración, no se predice.
        # La condición del linaje se alcanza de DOS maneras y el propio módulo lo dice (`PREVIEW_DEPENDENT_PATHS`,
        # FD-A5-PROMO-03): pedir la vista previa, o que el núcleo activo esté CERTIFICADO de verdad. En la segunda la
        # bandera vale `None` en el registro y en la regeneración, así que esa ruta **no** difiere. La forma anterior
        # --`True if current_condition() is False else None`-- daba por hecha la primera, y desde que la Enmienda 8
        # quedó certificada de verdad ponía este archivo rojo **él solo**, sin vista previa y sin compañía.
        flag = ".generated_under.core_certification_preview_requested"
        built = ors.build()
        # lo que la regeneración declara de sí misma es la condición real del proceso, no una predicción
        assert (built["generated_under"]["core_certification_preview_requested"]
                == (os.environ.get(ors.PREVIEW_FLAG) or None))
        same_flag = (record["generated_under"]["core_certification_preview_requested"]
                     == built["generated_under"]["core_certification_preview_requested"])
        esperado = [".provenance.source_data_digest", ".record_digest",
                    ".generated_under.the_lineage_gate_refused_the_active_core",
                    ".summary.shadow_failures"] + ([] if same_flag else [flag])
        diferencias = sorted(ors.regeneration_difference(record, built))
        # y ninguna ruta fuera de las cinco que dependen de la condición: una diferencia clínica pondría esto rojo
        assert set(diferencias) <= set(ors.PREVIEW_DEPENDENT_PATHS), diferencias
        assert diferencias == sorted(esperado)
    # el antecesor sigue siendo lo que era, y el sucesor lo nombra por su digesto de archivo
    assert hr.record_problems(record) == [] and record["record_digest"] == ors.pinned_digest()
    assert successor["provenance"]["supersedes"] == {"record": ors.SET_PATH.name,
                                                     "file_sha256": hr.file_sha256(ors.SET_PATH)}
    # y nadie revisó ninguna de las dos representaciones: no hay aprobación que haya viajado
    alcance = successor["succession"]["certification_scope"]
    assert alcance["the_predecessor_had_no_human_review_either"] is True
    assert alcance["ratification_transferred"] is False and alcance["no_human_review_is_fabricated_here"] is True


def test_a3b_the_preview_condition_is_declared_in_the_record(loaded):
    under = loaded["record"]["generated_under"]
    assert set(under) == {"core_certification_preview_requested", "the_lineage_gate_refused_the_active_core"}
    assert under["the_lineage_gate_refused_the_active_core"] is True
    assert under["core_certification_preview_requested"] is None
    assert "asked for twice" in loaded["record"]["preview_note"]


def test_a3d_control_la_bandera_de_la_vista_previa_se_lee_del_entorno_y_no_se_predice(monkeypatch):
    """`TD-2410`, control de la segunda causa: las DOS maneras de alcanzar la condición existen, y son distintas.

    `test_a3` predecía la bandera con «si la compuerta no refusa ahora, es que alguien pidió la vista previa». El primer
    bloque de abajo es exactamente el estado que esa predicción niega y que el árbol tiene desde que la Enmienda 8 quedó
    certificada de verdad: la compuerta **no** refusa y **nadie** pidió la vista previa. Bajo la forma anterior este
    estado ponía el archivo rojo él solo.
    """
    monkeypatch.delenv(ors.PREVIEW_FLAG, raising=False)
    sin_preview = ors._generated_under({"shadow_failures": []})
    assert sin_preview == {"core_certification_preview_requested": None,
                           "the_lineage_gate_refused_the_active_core": False}
    monkeypatch.setenv(ors.PREVIEW_FLAG, "PHASE2_AMENDMENT_8")
    con_preview = ors._generated_under({"shadow_failures": ["ensemble:lineage CoreLineageNotCertified"]})
    assert con_preview == {"core_certification_preview_requested": "PHASE2_AMENDMENT_8",
                           "the_lineage_gate_refused_the_active_core": True}
    # y las cinco rutas que dependen de la condición se dicen enteras, sin que ninguna otra entre
    assert len(ors.PREVIEW_DEPENDENT_PATHS) == 5


def test_a3c_control_the_difference_finder_finds_a_difference(loaded):
    record = loaded["record"]
    assert ors.regeneration_difference(record, record) == []
    forged = {**record, "items": {**record["items"],
                                  "opioid_35m:A": {**record["items"]["opioid_35m:A"], "title": "another title"}}}
    assert ors.regeneration_difference(record, forged) == [".items.opioid_35m:A.title"]


def test_a4_control_a_set_that_is_not_the_pinned_one_is_refused(tmp_path, loaded):
    """Un conjunto resellado con otro contenido: el sello cuadra consigo mismo y el índice lo rechaza igual."""
    body = {key: value for key, value in loaded["record"].items() if key != "record_digest"}
    body["items"] = {identifier: dict(item) for identifier, item in list(body["items"].items())[:2]}
    path = tmp_path / "forged.json"
    path.write_text(json.dumps(hr.seal(body)), encoding="utf-8")
    result = ors.load_set(path)
    assert result["ok"] is False
    assert any("the one the index pins" in problem for problem in result["problems"])
    assert any("one scenario per path and case" in problem for problem in result["problems"])


def test_a5_control_the_reader_never_raises(tmp_path):
    """Un paquete de revisión que no carga dice por qué; no se rompe en la cara de quien revisa."""
    missing = ors.load_set(tmp_path / "there-is-no-such-file.json")
    assert missing["ok"] is False and missing["problems"] and missing["items"] == {}
    broken = tmp_path / "broken.json"
    broken.write_text("[]", encoding="utf-8")
    assert ors.load_set(broken)["ok"] is False
    assert ors.item_problems("not an object") == ["a stored scenario is not an object"]
    assert ors.item_problems({"scenario_id": "x"})


def test_a6_control_a_scenario_missing_a_series_is_refused(loaded):
    item = dict(loaded["items"]["opioid_35m:A"])
    assert ors.item_problems(item) == []
    cropped = dict(item, series={key: value for key, value in list(item["series"].items())[:3]})
    assert any("not the clinical variables" in problem for problem in ors.item_problems(cropped))
    shifted = dict(item, series={**item["series"],
                                 "spo2": [{"minute": point["minute"] + 1, "value": point["value"]}
                                          for point in item["series"]["spo2"]]})
    assert any("not on the same minutes" in problem for problem in ors.item_problems(shifted))


def test_a7_control_a_title_that_promises_an_order_the_encounter_did_not_give_is_refused(loaded):
    """La propiedad del registro que nació del defecto de E4, probada en las dos direcciones."""
    item = dict(loaded["items"]["opioid_35m:K"])
    assert item["not_reached"] and item["same_course_as"] == "opioid_35m:B"
    assert ors.item_problems(item) == []
    forged = dict(item, not_reached=[dict(item["not_reached"][0], order="Reassess in 10 minutes.")])
    assert any("one of the turns it ran" in problem for problem in ors.item_problems(forged))


def test_a8_control_the_limitations_are_the_ones_the_review_states(loaded):
    assert [entry["id"] for entry in loaded["limitations"]] == list(ors.LIMITATION_IDS)
    assert ors._limitation_problems(loaded["limitations"]) == []
    assert ors._limitation_problems(loaded["limitations"][:3]) != []
    assert ors._limitation_problems([{"id": entry["id"], "text": ""} for entry in loaded["limitations"]]) != []


# -- B · que la familia corre por el núcleo común ----------------------------------------------------------------
def test_b1_the_family_is_live_in_the_shadow_and_no_new_family_was_opened(found):
    import runtime_shadow as rs
    assert found["runs_in_the_shadow"] is True
    assert tuple(found["live_families"]) == tuple(rs.LIVE_FAMILIES) == ("gi_bleed", "opioid")


def test_b2_the_adapter_is_read_not_asserted(found):
    import runtime_shadow_families as rsf
    adapter = rsf.adapter_for(ors.FAMILY)
    assert found["adapter"]["version"] == adapter.version
    assert tuple(found["adapter"]["cases"]) == tuple(adapter.cases) == ors.CASES
    assert tuple(found["adapter"]["maps"]) == tuple(adapter.maps)
    assert found["adapter"]["live_flag_of_the_adapter"] is bool(adapter.live)


def test_b3_no_authority_was_opened(found):
    import runtime_shadow as rs
    assert found["authority_is_off"] is True and rs.COMMON_CORE_RUNTIME_AUTHORITY is False


# -- C · los invariantes ------------------------------------------------------------------------------------------
def test_c1_zero_violations_after_requalification_and_zero_of_the_new_ones(found):
    summary = found["summary"]
    assert summary["trajectories"] == 18
    assert summary["violations_after_requalification"] == 0
    assert summary["added_here_violations"] == 0
    assert summary["cross_trajectory_violations"] == 0
    assert summary["checks_that_could_not_run"] == []


def test_c2_the_requalifications_are_published_in_full_not_forgiven(found):
    summary = found["summary"]
    assert summary["requalified_because_no_authority_owns_the_variable"] == \
        summary["violations_as_the_inherited_layer_counts_them"] == 8
    assert summary["requalified_causes"]
    assert "No es una violación perdonada" in summary["what_a_requalification_is_not"]


def test_c3_the_divergences_are_the_measurement_of_this_stage(found):
    assert found["summary"]["divergences"] == 60


def test_c4_the_candidate_lineage_is_declared_and_not_hidden(found, loaded):
    failures = found["summary"]["shadow_failures"]
    assert failures and any("CANDIDATE" in failure for failure in failures)
    declared = next(entry for entry in loaded["limitations"] if entry["id"] == "THE_CORE_LINEAGE_IS_A_CANDIDATE")
    assert "CANDIDATE" in declared["text"]


# -- D · la limitación dura del alcance ---------------------------------------------------------------------------
def test_d1_the_twenty_minute_control_is_the_first_declared_limitation(loaded):
    first = loaded["limitations"][0]
    assert first["id"] == "UNTREATED_COURSE_ENDS_AT_MINUTE_20"
    assert "minute 20" in first["text"] and "no control" in first["text"]
    assert "not something that was fixed by lengthening" in first["text"]


def test_d2_the_untreated_paths_end_where_the_engine_stops(loaded):
    """H es el control: su frontera es el minuto en que el motor dejó de avanzar, y los tratados siguen a 60."""
    boundaries = {identifier: body["boundary"]["minute"] for identifier, body in loaded["items"].items()}
    assert boundaries["opioid_35m:H"] == boundaries["opioid_67f:H"] == 20
    assert boundaries["opioid_35m:A"] == boundaries["opioid_67f:A"] == 60


# -- E · lo que el paquete NO es ------------------------------------------------------------------------------------
def test_e1_the_record_says_of_itself_that_nobody_reviewed_it(found):
    assert found["what_this_set_is_not"] == {"faculty_review": ors.NOT_REVIEWED_YET, "wiring": ors.NOT_WIRED}


def test_e2_the_package_is_not_wired_to_any_screen():
    """Medido, no afirmado: la aplicación no importa este módulo y ninguna pantalla lo nombra."""
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "test_opioid_review_set" not in app
    users = [path.name for path in ROOT.glob("*.py")
             if not path.name.startswith("test_") and "test_opioid_review_set" in path.read_text(encoding="utf-8")]
    assert users == [], f"un módulo de la aplicación importa el paquete: {users}"


def test_e3_no_review_store_was_written(found):
    source = (ROOT / "test_opioid_review_set.py").read_text(encoding="utf-8")
    for forbidden in ("write_summary", "openai", "OpenAI", "anthropic", "ai_interpreter"):
        assert forbidden not in source


def test_e4_the_wiring_cost_is_measured_on_the_package_that_is_already_wired(found):
    wiring = found["wiring"]
    assert set(wiring["modules_the_wired_package_needs"]) == set(ors.WIRING_PARTS)
    assert all(count > 0 for count in wiring["modules_the_wired_package_needs"].values())
    assert wiring["touch_points_in_app"] > 0
    assert "MRS_FACULTY_STAGE3B_GATE" in wiring["operator_gates_today"]


# -- F · el documento --------------------------------------------------------------------------------------------
def test_f1_the_published_document_is_the_one_the_measurement_generates():
    assert (ROOT / ors.DOCUMENT).read_text(encoding="utf-8") == ors.render_all(), \
        "el documento publicado no es el que genera render_all()"


def test_f2_the_document_is_deterministic():
    assert ors.render_all() == ors.render_all()


def test_f3_the_fingerprint_is_pinned(found):
    assert ors.consolidation_fingerprint(found) == PINNED_FINGERPRINT


def test_f3_control_a_changed_measurement_changes_the_fingerprint(found):
    changed = dict(found, summary=dict(found["summary"], violations_after_requalification=1))
    assert ors.consolidation_fingerprint(changed) != PINNED_FINGERPRINT


def test_f4_the_document_lives_outside_the_sealed_records():
    assert ors.DOCUMENT.startswith("docs/") and "revision" not in ors.DOCUMENT
