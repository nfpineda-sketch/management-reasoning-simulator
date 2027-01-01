"""C-D8 a C-D11 y C-D34: las aserciones del triaje del colapso. La herramienta es `test_gi_collapse_triage_analysis`.

Lo que protege:
  * que las **tres situaciones** del mandato estén separadas y que cada clase sólo se asigne con su evidencia;
  * que la frontera del paciente no tratado sea **ruidosa**: el núcleo se niega y su mensaje nombra lo que falta;
  * que **ningún umbral de arresto** se invente en esta capa, y que los cupos clínicos del núcleo sigan UNSET;
  * que **ritmo, pulso, gasto y perfusión** sigan siendo cuatro canales y no uno reescalado, y que el pulso **no**
    se derive de la presión;
  * que la regla del colapso siga apagada y que **nadie** la declare;
  * que el defecto heredado de `congestion_visible` tenga al lado la pregunta que sí distingue.

Lo que NO protege: ninguna magnitud está calibrada, la regla del colapso **no** se enciende y **ninguna persona
docente** ha revisado nada de esto.
"""
from __future__ import annotations

import pytest

import test_gi_collapse_triage_analysis as an


# == a · las tres situaciones, separadas y con su evidencia =======================================================
def test_a1_hay_tres_situaciones_y_una_cuarta_que_es_un_defecto():
    assert an.SITUATIONS == (an.REPRESENTED, an.FRONTIER, an.ARTEFACT)
    assert len(set(an.SITUATIONS)) == 3
    assert an.SILENT_FRONTIER not in an.SITUATIONS
    for name in an.SITUATIONS + (an.SILENT_FRONTIER,):
        assert an.WHAT_EACH_CLASS_REQUIRES[name].strip()


@pytest.mark.parametrize("case_id", an.CASES)
def test_a2_en_el_horizonte_publicado_todo_final_es_un_artefacto(case_id):
    """El hallazgo, fijado: ninguna trayectoria publicada de esta familia acaba por algo que haga el paciente."""
    found = an.triage(case_id)
    published = [f"{arm}@{found['published_horizon']}" for arm in an.ARMS]
    assert set(published) <= set(found["by_situation"][an.ARTEFACT]), found["by_situation"]
    for arm in an.ARMS:
        assert found["arms"][arm]["at_the_published_horizon"]["ran"] is True, arm


@pytest.mark.parametrize("case_id", an.CASES)
def test_a3_el_paciente_no_tratado_llega_a_una_frontera_y_el_tratado_no(case_id):
    found = an.triage(case_id)
    for arm in ("untreated", "uncontrolled_source"):
        beyond = found["arms"][arm]["beyond_it"]
        assert beyond["situation"] == an.FRONTIER, (arm, beyond)
        assert beyond["a_frontier_was_reached"] is True
        assert beyond["first_horizon_that_refused"] == beyond["last_horizon_that_ran"] + 1
        # Y la frontera cae MÁS ALLÁ del horizonte publicado: por eso ningún estudio publicado la toca.
        assert beyond["last_horizon_that_ran"] > found["published_horizon"]
    for arm in ("transfusion", "source_controlled"):
        beyond = found["arms"][arm]["beyond_it"]
        assert beyond["a_frontier_was_reached"] is False, (arm, beyond)
        assert beyond["situation"] == an.ARTEFACT


@pytest.mark.parametrize("case_id", an.CASES)
def test_a4_la_frontera_es_ruidosa_y_nombra_lo_que_falta(case_id):
    """Una frontera silenciosa no es una frontera: es un defecto. Ésta dice minuto, pulso, regla y qué está TBD."""
    beyond = an.triage(case_id)["arms"]["untreated"]["beyond_it"]
    assert beyond["refusal"] == "UnresolvedBoundary"
    assert all(beyond["the_model_named_what_is_missing"].values()), beyond["the_model_named_what_is_missing"]
    assert "no declared terminal transition applied" in beyond["said"]


# == b · los estados de colapso que sí se representan =============================================================
@pytest.mark.parametrize("case_id", an.CASES)
def test_b1_un_pulso_con_una_presion_casi_nula_es_un_colapso_profundo_representado(case_id):
    found = an.the_represented_states(case_id)
    deep = found["profound_collapse_with_a_pulse"]
    assert deep["situation"] == an.REPRESENTED
    assert deep["pulse_present"] is True and deep["map"] < 1.0, deep
    assert deep["output_rel"] < 0.01 and deep["crt_s"] > 5.0, deep
    # Y la evidencia son los cuatro canales, no una etiqueta.
    assert sorted(deep["evidence"]) == sorted(list(an.CHANNELS) + ["estado_terminal"])


@pytest.mark.parametrize("case_id", an.CASES)
def test_b2_el_arresto_sin_pulso_no_se_alcanza_en_esta_familia_y_se_dice(case_id):
    found = an.the_represented_states(case_id)
    arrest = found["arrest_without_a_pulse"]
    assert arrest["situation"] == an.FRONTIER
    assert arrest["minutes_without_a_pulse"] == [] and arrest["terminal_minutes"] == []
    assert "ningún caso declara un evento de ritmo" in arrest["why"]


# == c · ritmo, pulso, gasto y perfusión, separados ===============================================================
@pytest.mark.parametrize("case_id", an.CASES)
def test_c1_son_cuatro_canales_y_no_uno_reescalado(case_id):
    found = an.the_four_channels_are_separate(case_id)
    assert found["ran"] is True
    assert found["the_four_channels_are_four_sets_of_fields"] is True
    assert found["monitor_rate_and_pulse_rate_are_two_fields"] is True
    assert found["output_and_perfusion_are_not_one_number"] is True
    assert sorted(found["fields_of_each_channel"]) == sorted(an.CHANNELS)


@pytest.mark.parametrize("case_id", an.CASES)
def test_c2_el_pulso_no_se_deriva_de_la_presion(case_id):
    """Si se derivara, la presión más baja de la corrida lo apagaría. Medido: no lo apaga."""
    found = an.the_four_channels_are_separate(case_id)
    assert found["lowest_map_in_the_run"] < 5.0, found
    assert found["pulse_at_the_lowest_map"] is True
    assert found["a_pulse_with_a_map_near_zero_is_representable"] is True


@pytest.mark.parametrize("case_id", an.CASES)
def test_c3_la_disociacion_de_las_dos_frecuencias_existe_y_no_se_ejercita_aqui(case_id):
    """Dos campos distintos y cero minutos en que difieran: las dos cosas se dicen, y contar cero es el resultado."""
    found = an.the_four_channels_are_separate(case_id)
    assert found["monitor_rate_and_pulse_rate_are_two_fields"] is True
    assert found["minutes_where_the_two_rates_differ"] == 0
    assert found["the_rate_dissociation_is_exercised_in_this_family"] is False


# == d · ningún umbral inventado, y los cupos del núcleo siguen UNSET =============================================
def test_d1_esta_capa_no_inventa_ningun_umbral():
    assert an.no_invented_threshold_problems() == []


def test_d2_el_detector_de_umbrales_muerde():
    """Un detector que no muerde no mide nada: se le da una fuente con un umbral y tiene que cazarlo."""
    import pathlib
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        probe = pathlib.Path(folder) / "probe.py"
        probe.write_text("arrest_threshold = 0.35\nif map_mmhg < 25.0:\n    pass\n", encoding="utf-8")
        found = an.no_invented_threshold_problems(probe)
    kinds = sorted({row["que"] for row in found})
    assert kinds == ["UN_NOMBRE_DE_UMBRAL", "UN_NUMERO_CON_COMA_QUE_NO_ESTA_DECLARADO"], found


def test_d3_los_cinco_cupos_clinicos_del_colapso_siguen_sin_valor():
    found = an.the_unset_slots()
    assert found["revision"] == "P2M-2"
    assert set(found["collapse_profile_defaults"].values()) == {"None"}, found["collapse_profile_defaults"]
    assert len(found["collapse_profile_defaults"]) == 5
    assert found["rosc"] == "ROSC_NOT_CURRENTLY_MODELED"
    assert found["a_pulseless_rhythm_is_arrest_not_collapse"] == "ARREST"
    assert sorted(found["the_two_graded_inputs"]) == ["oxygen_delivery_failure", "perfusion_failure"]


def test_d4_la_regla_del_colapso_sigue_apagada_y_nadie_la_declara():
    found = an.the_collapse_rule()
    assert found["the_rule_is_off_by_default"] is True
    assert found["cases_that_declare_the_rule"] == [] and found["nobody_declares_it"] is True
    # El denominador se MIDE y no se cita: el banco anclable creció desde que se publicó «0 de 10».
    assert found["anchorable_cases"] >= 10, found["anchorable_cases"]
    assert "no termina un encuentro" in found["and_it_would_not_end_an_encounter"]


# == e · el defecto heredado de la congestión, con la pregunta que sí distingue ====================================
def test_e1_congestion_visible_se_cumple_por_empate_y_la_estricta_no():
    found = an.congestion_visible_without_the_tie()
    assert found["it_is_true"] is True
    assert found["the_strict_answer"] is False
    assert found["the_two_disagree"] is True and found["the_difference_is_the_tie"] is True
    assert found["lung_water_with_fluid"] == found["lung_water_without_fluid"] == 0.0
    # Y sigue sin corregirse donde vive, que es lo que esta capa no puede ni debe tocar.
    assert "clinical_core/" in found["not_repaired_here"]
    assert found["computed_outside_the_core"] is True
