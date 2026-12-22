"""Las pruebas de la siguiente integración de `R1-04`, con sus controles.

Lo que se comprueba aquí no es que el ciclo funcione —eso ya está publicado— sino que lo que esta línea mide sea lo
que dice: el horizonte en los dos motores, la intersección vacía, los campos que el núcleo no lee, la región que no
se distingue dentro del encuentro, y que **nada** de la fisiología se tocó.
"""
from __future__ import annotations

from pathlib import Path

import pytest

import test_edema_r1_04_analysis as ed

ROOT = Path(__file__).resolve().parent

PINNED_FINGERPRINT = "d6d8495be003638ee6aea616975300c8471f9a55d0c6b7044763b2e9c1b7f86e"


@pytest.fixture(scope="module")
def found():
    return ed.measured()


# -- A · el documento ---------------------------------------------------------------------------------------------
def test_a1_the_published_document_is_the_one_the_measurement_generates():
    assert (ROOT / ed.DOCUMENT).read_text(encoding="utf-8") == ed.render_all(), \
        "el documento publicado no es el que genera render_all()"


def test_a2_the_document_is_deterministic():
    assert ed.render_all() == ed.render_all()


def test_a3_the_fingerprint_is_pinned(found):
    assert ed.measurement_fingerprint(found) == PINNED_FINGERPRINT


def test_a3_control_a_changed_measurement_changes_the_fingerprint(found):
    changed = dict(found, minutes=found["minutes"] + 5)
    assert ed.measurement_fingerprint(changed) != PINNED_FINGERPRINT


def test_a4_the_document_lives_outside_the_sealed_records():
    assert ed.DOCUMENT.startswith("docs/") and "revision" not in ed.DOCUMENT


# -- B · lo que el ciclo declara, leído de las trayectorias ----------------------------------------------------------
def test_b1_the_variables_are_read_from_the_trajectories_and_not_written_here(found):
    import test_case_trajectories as tct
    declared = found["declared_variables"]
    fields = {item.field for trajectory in tct.TRAJECTORIES if trajectory.case_id == ed.CASE
              for turn in trajectory.turns for item in turn.expects}
    assert set(declared) == fields == {"respiratory_rate", "sbp", "spo2", "work_of_breathing"}
    assert sum(row["turns"] for row in declared.values()) == 24


def test_b2_the_core_reads_three_of_the_four_and_the_fourth_is_named(found):
    reads = found["core_reads"]
    assert [field for field, row in reads.items() if row["the_core_reads_it"]] == \
        ["respiratory_rate", "sbp", "spo2"]
    assert reads["work_of_breathing"]["the_core_reads_it"] is False
    assert reads["work_of_breathing"]["named_as_absent"] is True
    assert "work_of_breathing" in ed.NOT_IN_THE_CORE


def test_b3_control_a_field_with_no_core_channel_is_not_given_a_similar_one():
    assert ed.core_reads("work_of_breathing")["core_channel"] is None
    assert ed.core_reads("spo2")["core_channel"] == "spo2"


# -- C · el mapeo y el horizonte -----------------------------------------------------------------------------------
def test_c1_the_registered_adapter_maps_only_oxygen(found):
    import runtime_shadow_families as fam
    registered = fam.ADAPTERS[ed.FAMILY]
    assert tuple(registered.maps) == ("oxygen",)
    assert registered.decongestion_per_min == 0.0 and registered.live is False
    mapped = [row["order"] for row in found["mapping"] if row["the_registered_adapter_maps_it"]]
    assert mapped == ["oxygen"]


def test_c2_niv_is_a_declared_gap_in_both_adapters(found):
    row = next(item for item in found["mapping"] if item["order"] == "niv")
    assert row["the_registered_adapter_maps_it"] is False
    assert row["the_development_adapter_maps_it"] is False
    assert "no core target" in row["declared_gap"]


def test_c3_the_intersection_is_empty_and_that_is_the_answer(found):
    intersection = found["intersection"]
    assert intersection["the_intersection_is_empty"] is True
    assert intersection["both"] == ()
    assert set(intersection["the_room_shows"]) == {"niv", "nitroglycerin", "fluid"}
    assert intersection["the_core_maps"] == ("oxygen",)


def test_c4_control_the_intersection_would_say_so_if_it_were_not_empty():
    """Control: si una orden que la sala muestra tuviera blanco en el núcleo, la intersección lo diría."""
    rows = [{"order": "niv", "words": "x", "room_verdict": ed.SUFFICIENT, "core_maps_it": True},
            {"order": "fluid", "words": "y", "room_verdict": ed.NOT_SEEN, "core_maps_it": True}]
    found = ed.the_empty_intersection(rows)
    assert found["the_intersection_is_empty"] is False and found["both"] == ("niv",)


def test_c5_an_order_the_core_does_not_map_has_no_horizon_to_measure():
    row = ed.core_horizon("niv", 0)
    assert row["the_adapter_maps_it"] is False and row["first_divergence"] == {}
    assert "no tiene blanco" in row["why"]


def test_c6_oxygen_needs_its_own_fraction_or_it_is_the_same_run():
    """Control del payload: sin fracción inspirada propia, una orden de oxígeno no cambia nada y lo diría."""
    assert ed.ORDER_PAYLOAD["oxygen"] == {"fio2": 0.40}
    with_it = ed.core_horizon("oxygen", 0)
    assert with_it["first_divergence"].get("spo2") == 1
    assert with_it["at_the_end"]["spo2"] > with_it["waiting_at_the_end"]["spo2"]


def test_c7_the_core_pressure_does_not_move_in_this_family(found):
    row = found["core"]["oxygen"]
    assert row["at_the_end"]["sbp"] == row["waiting_at_the_end"]["sbp"]
    assert "sbp" in row["channels_that_never_separate"]
    assert found["declared_variables"]["sbp"]["turns"] == 2


def test_c8_the_room_horizon_is_reused_and_not_remeasured(found):
    import test_case_trajectories as tct
    published = tct.horizons_of_case(ed.CASE)
    assert found["room"]["horizon_minutes"] == published["horizon_minutes"] == 60
    assert found["room"]["shows_nothing_within_the_horizon"] == tuple(published["show_nothing_within_the_horizon"])
    assert found["room"]["shows_nothing_within_the_horizon"] == ("diuretic",)


# -- D · la región que no se distingue dentro del encuentro -----------------------------------------------------------
def test_d1_the_three_witnesses_are_indistinguishable_when_the_therapy_is_given_at_minute_zero(found):
    first = found["witnesses"][0]
    assert first["at_minute"] == 0
    assert first["witnesses"] == 3 and first["distinct_readings"] == 1
    assert first["the_witnesses_are_distinguishable"] is False


def test_d2_only_the_low_witness_separates_when_the_therapy_comes_later(found):
    later = found["witnesses"][1]
    assert later["at_minute"] == 30 and later["distinct_readings"] == 2
    readings = later["readings"]
    assert readings["LOW"]["lung_water_at_the_end"] > 0
    assert readings["CENTER_REFERENCE"]["lung_water_at_the_end"] == \
        readings["HIGH"]["lung_water_at_the_end"] == 0.0


def test_d3_the_core_respiratory_rate_does_not_respond_to_decongestion(found):
    """Medido, y es lo que el registro de generalización ya declaraba: la FR no lee el agua pulmonar."""
    for row in found["witnesses"]:
        rates = {reading["respiratory_rate_at_the_end"] for reading in row["readings"].values()}
        assert len(rates) == 1, "la frecuencia respiratoria del núcleo respondió a la descongestión"
    import management_generalization_record as rec
    assert rec.EDEMA["respiratory_rate_follows"] is False


def test_d4_no_witness_is_chosen(found):
    adapters = found["adapters"]
    assert adapters["registered_decongestion_rate"] == 0.0
    assert set(adapters["witnesses"]) == {"LOW", "CENTER_REFERENCE", "HIGH"}
    assert "ninguno está elegido" in adapters["nothing_is_chosen"]


# -- E · las cinco formas ---------------------------------------------------------------------------------------------
def test_e1_the_five_forms_are_all_represented(found):
    forms = {row["id"]: row for row in found["five_forms"]}
    assert set(forms) == {"CONCORDANTE", "PARCIAL", "AUSENTE", "DETERIORO_INESPERADO", "NECESIDAD_DE_MODIFICAR"}
    assert all(row["it_is_represented"] for row in forms.values())
    assert forms["NECESIDAD_DE_MODIFICAR"]["count"] == 4


def test_e2_the_verdict_the_axis_never_emits_is_said_and_not_hidden(found):
    never = found["never_emitted"]
    assert never["never_emitted"] == ("NONE_OF_THE_EXPECTED",)
    assert "no se fabrica" in never["what_it_means"]
    forms = {row["id"]: row for row in found["five_forms"]}
    assert forms["AUSENTE"]["answered_with"] == "against_waiting"


def test_e3_the_fifth_form_is_derived_from_what_is_already_measured(found):
    """Control: la quinta forma no inventa un veredicto; se apaga cuando el turno fue concordante."""
    obliged = [(row["id"], entry) for row in found["cycle"]["trajectories"] for entry in row["fifth_form"]
               if entry["obliges_a_change"]]
    assert obliged and all(entry["verdict"] != "CONCORDANT" for _, entry in obliged)
    assert all(entry["no_better_than_at_arrival"] for _, entry in obliged)
    concordant = [entry for row in found["cycle"]["trajectories"] for entry in row["fifth_form"]
                  if entry["verdict"] == "CONCORDANT"]
    assert concordant and not any(entry["obliges_a_change"] for entry in concordant)


def test_e4_the_contrast_the_cycle_teaches_is_in_the_material(found):
    obliged = [(row["id"], entry) for row in found["cycle"]["trajectories"] for entry in row["fifth_form"]
               if entry["obliges_a_change"]]
    changed = [item for item in obliged if item[1]["the_course_changed_after_it"]]
    assert len(obliged) == 4 and len(changed) == 3
    assert [item[0] for item in obliged if item not in changed] == ["TRAJ-R1-04-C"]


# -- F · lo que esta línea no hizo ----------------------------------------------------------------------------------
def test_f1_no_family_was_opened_to_the_shadow_and_no_authority_was_widened(found):
    import runtime_shadow as rs
    assert found["adapters"]["the_family_is_live_in_the_shadow"] is False
    assert tuple(rs.LIVE_FAMILIES) == ("gi_bleed", "opioid")
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_f2_the_encounter_was_not_lengthened(found):
    import test_case_trajectories as tct
    assert found["minutes"] == ed.MINUTES == tct.HORIZON_MINUTES == 60


def test_f3_no_model_is_called_and_no_record_is_written():
    source = (ROOT / "test_edema_r1_04_analysis.py").read_text(encoding="utf-8")
    for forbidden in ("openai", "OpenAI", "anthropic", "ai_interpreter", "write_summary", "hr.write"):
        assert forbidden not in source
