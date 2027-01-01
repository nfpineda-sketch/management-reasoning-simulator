"""GI-D5: las aserciones de las cuatro capas del laboratorio. La herramienta es `test_gi_laboratory_route_analysis`.

Lo que protege:
  * que las cuatro capas —verdad fisiológica, momento de la muestra, disponibilidad del resultado y resultado
    efectivamente conocido— estén **separadas**, cada una con su nombre y su sitio, y que ninguna se complete sola;
  * que **pedir un examen no mueva la física**, medido sobre el motor que sí la mueve, con un control positivo que
    demuestra que la medición caza una escritura si la hubiera;
  * que la muestra **congele la verdad de su minuto** y que el número publicado no sea el del presente;
  * que la ruta del núcleo esté **activada de verdad**: escribe, se lee de vuelta y revertirla deja el estado
    idéntico byte a byte;
  * que tener ruta **no sea** tener autoridad, y que una lectura nunca escriba.

Lo que NO protege: ninguna magnitud está calibrada y **ninguna persona docente** ha revisado nada de esto.
"""
from __future__ import annotations

import pytest

import laboratory_route as route
import laboratory_site
import test_gi_laboratory_route_analysis as an


# == a · las cuatro capas existen, se llaman y no se completan solas ===============================================
def test_a1_hay_exactamente_cuatro_capas_y_cada_una_declara_su_contrato():
    assert route.LAYERS == (route.PHYSIOLOGICAL_TRUTH, route.SPECIMEN, route.AVAILABILITY, route.KNOWN)
    assert len(route.LAYERS) == 4 and len(set(route.LAYERS)) == 4
    for layer in route.LAYERS:
        contract = dict(route.LAYER_CONTRACT[layer])
        assert contract["is"].strip() and contract["is_not"].strip()
        assert contract["legacy_site"].strip() and contract["core_site"].strip()


def test_a2_una_lectura_lleva_las_cuatro_capas_separadas():
    item = route.reading("hemoglobin_g_dl", value=7.63, drawn_at_min=12, available_at_min=22, engine="common_core")
    assert item[route.SPECIMEN]["minute"] == 12 and item[route.AVAILABILITY]["minute"] == 22
    assert item[route.AVAILABILITY]["turnaround_min"] == 10
    # La cuarta queda VACÍA y lo dice: un resultado que nadie ha leído es un estado legítimo.
    assert item[route.KNOWN]["minute"] is None and item[route.KNOWN]["nobody_has_read_it_yet"] is True
    assert item["is_the_patients_value"] is False and item["why_not"]


def test_a3_la_cuarta_capa_no_se_rellena_con_la_disponibilidad():
    """La confusión que esta capa existe para impedir: si nadie registró el conocimiento, no se inventa."""
    item = route.reading("lactate_mmol_l", value=4.4, drawn_at_min=0, available_at_min=5, engine="common_core")
    assert item[route.KNOWN]["minute"] is None
    assert item[route.KNOWN]["minute"] != item[route.AVAILABILITY]["minute"]
    known = route.reading("lactate_mmol_l", value=4.4, drawn_at_min=0, available_at_min=5, known_at_min=9,
                          engine="common_core")
    assert known[route.KNOWN]["minute"] == 9 and known[route.KNOWN]["nobody_has_read_it_yet"] is False


@pytest.mark.parametrize("kwargs,refusal", [
    ({"drawn_at_min": 10, "available_at_min": 5}, route.AVAILABLE_BEFORE_DRAWN),
    ({"drawn_at_min": 0, "available_at_min": 10, "known_at_min": 3}, route.KNOWN_BEFORE_AVAILABLE),
    ({"drawn_at_min": 1.5, "available_at_min": 10}, route.MINUTE_NOT_AN_INTEGER),
])
def test_a4_el_orden_de_las_capas_falla_cerrado(kwargs, refusal):
    with pytest.raises(route.LaboratoryRouteRefused) as refused:
        route.reading("hemoglobin_g_dl", value=7.0, engine="common_core", **kwargs)
    assert refusal in str(refused.value)


def test_a5_un_campo_no_declarado_y_un_valor_que_no_es_numero_fallan_cerrado():
    with pytest.raises(route.LaboratoryRouteRefused) as refused:
        route.reading("potassium_mmol_l", value=5.1, drawn_at_min=0, available_at_min=5, engine="core")
    assert route.FIELD_NOT_DECLARED in str(refused.value)
    with pytest.raises(route.LaboratoryRouteRefused) as refused:
        route.reading("hemoglobin_g_dl", value=float("nan"), drawn_at_min=0, available_at_min=5, engine="core")
    assert route.NOT_A_FINITE_NUMBER in str(refused.value)
    with pytest.raises(route.LaboratoryRouteRefused) as refused:
        route.reading("hemoglobin_g_dl", value=7.0, drawn_at_min=0, available_at_min=5, engine="")
    assert route.NO_ENGINE_NAMED in str(refused.value)


# == b · pedir un examen revela información y NO mueve la física ===================================================
@pytest.mark.parametrize("case_id", an.CASES)
def test_b1_pedir_cualquier_examen_de_la_familia_no_mueve_al_paciente(case_id):
    found = an.asking_moves_nothing(case_id)
    asked = {name: row for name, row in found["channels"].items() if row.get("declared_by_the_case")}
    assert len(asked) == 5, sorted(asked)
    assert found["channels_that_moved_the_patient"] == []
    for name, row in sorted(asked.items()):
        assert row["the_physiology_is_identical"] is True, name
        # Lo único que se movió es el REGISTRO de lo revelado, nunca el paciente.
        assert set(row["all_keys_that_moved"]) <= set(an.THE_RECORD_OF_WHAT_WAS_REVEALED), (name, row)
        assert any(value is not None for value in row["what_the_resident_would_read"].values()), name


def test_b2_el_control_positivo_caza_una_escritura_en_el_paciente():
    """Si con el rompedor puesto la medición siguiera diciendo «nada se movió», no mediría nada."""
    broken = an.asking_moves_nothing(an.CASES[0], breaker=True)
    assert len(broken["channels_that_moved_the_patient"]) == 5, broken["channels_that_moved_the_patient"]
    for name in broken["channels_that_moved_the_patient"]:
        assert broken["channels"][name]["keys_of_the_patient_that_moved"] == ["family_state"], name
        assert broken["channels"][name]["the_physiology_is_identical"] is False


def test_b3_el_rompedor_no_esta_en_el_motor_sellado():
    """El rompedor vive en memoria: `family_engine.py` no nombra ni su campo ni su valor."""
    source = (an.RAIZ / "family_engine.py").read_text(encoding="utf-8")
    assert str(an.BREAKER_VALUE) not in source
    assert "_breaker" not in source and an.STUDY_ID not in source


def test_b4_la_ruta_no_puede_mover_la_fisica_y_lo_declara():
    assert route.ASKING_REVEALS_IT_DOES_NOT_CHANGE.startswith("ASKING_FOR_A_TEST_REVEALS")
    assert "no mueve la física" in route.what_this_route_does_not_do()[0]
    # Y la declaración nombra a quien lo demuestra, en vez de prometerlo.
    assert "test_gi_laboratory_route_analysis" in route.WHO_PROVES_IT


# == c · la muestra congela la verdad de su minuto =================================================================
@pytest.mark.parametrize("case_id", an.CASES)
@pytest.mark.parametrize("channel", ("hemoglobin", "lactate", "basic_labs"))
def test_c1_el_numero_publicado_es_el_de_la_muestra_y_no_el_del_presente(case_id, channel):
    found = an.the_specimen_freezes_its_minute(case_id, channel=channel)
    assert found["published_result"] is not None
    assert found["the_published_result_is_the_specimen_not_the_present"] is True, found
    # Y la separación no es vacía: el paciente SÍ cambió durante la espera.
    assert found["the_two_numbers_differ"] is True, found
    assert found["collected_at_min"] == found["drawn_at_min"]
    assert found["time_min"] == found["drawn_at_min"] + found["turnaround_min"]
    assert found["time_min"] > found["collected_at_min"]


def test_c2_el_canal_del_lactato_es_una_funcion_de_mas_de_una_variable_oculta():
    """Medido, no supuesto: por eso la verdad de un canal se pregunta al motor y no se le lee una variable."""
    for case_id in an.CASES:
        assert an.the_specimen_freezes_its_minute(case_id, channel="lactate")[
            "the_channel_is_a_function_of_more_than_that_variable"] is True
        assert an.the_specimen_freezes_its_minute(case_id, channel="hemoglobin")[
            "the_channel_is_a_function_of_more_than_that_variable"] is False


# == d · los dos relojes, y la disponibilidad que no es conocimiento ===============================================
def test_d1_los_dos_relojes_son_distintos_en_los_estudios_de_laboratorio():
    found = an.the_two_clocks()
    assert set(found["studies_where_the_two_clocks_differ"]) >= {"hemoglobin", "lactate", "vbg", "basic_labs"}
    for name in found["studies_where_the_two_clocks_differ"]:
        row = found["by_study"][name]
        assert row["the_resident_is_busy_for_min"] < row["the_result_comes_back_after_min"], (name, row)
    # Y ninguna de estas cifras se escribe en este arnés.
    assert "clinical_time" in found["read_from"]


@pytest.mark.parametrize("case_id", an.CASES)
def test_d2_un_resultado_pendiente_no_esta_en_la_sala_y_el_motor_lo_dice(case_id):
    found = an.is_availability_the_same_as_knowing(case_id)
    assert found["the_engine_separates_pending_from_available"] is True, found
    assert found["while_it_was_pending"]["pending_results"], found
    assert "hemoglobin" in found["once_it_arrived"]["channels_in_the_room"]
    assert found["once_it_arrived"]["time_min"] > found["once_it_arrived"]["collected_at_min"]


def test_d3_nada_en_el_resultado_dice_si_el_residente_lo_leyo():
    """El hallazgo, fijado: la cuarta capa NO vive en el motor. Vive sólo en el Management Trace."""
    found = an.is_availability_the_same_as_knowing()
    assert found["any_field_says_whether_the_resident_read_it"] == []
    sites = an.where_each_layer_lives()["layers"]
    assert sites[route.KNOWN]["modules"] and "clinical_trace.py" in sites[route.KNOWN]["modules"]
    assert "family_engine.py" not in sites[route.KNOWN]["modules"]
    # Y las otras tres sí viven en el motor.
    assert "family_engine.py" in sites[route.SPECIMEN]["modules"]
    assert "family_engine.py" in sites[route.AVAILABILITY]["modules"]


# == e · la ruta del núcleo, activada ==============================================================================
@pytest.mark.parametrize("case_id", an.CASES)
def test_e1_la_ruta_escribe_solo_su_region_y_revertirla_deja_el_estado_identico(case_id):
    found = an.the_core_route_activated(case_id)
    assert found["the_region_is_the_only_key_that_moved"] == [laboratory_site.REGION_KEY]
    assert found["write_problems"] == []
    assert found["reverting_restores_the_state_byte_for_byte"] is True


@pytest.mark.parametrize("case_id", an.CASES)
def test_e2_lo_escrito_se_lee_de_vuelta_con_sus_cuatro_capas(case_id):
    found = an.the_core_route_activated(case_id)
    for field in ("hemoglobin_g_dl", "lactate_mmol_l"):
        back = found["read_back"][field]
        assert back is not None, field
        assert sorted(back) == sorted(route.LAYERS), field
        assert back[route.SPECIMEN]["minute"] == found["drawn_at_min"]
        assert back[route.AVAILABILITY]["minute"] == found["available_at_min"]
        assert back[route.KNOWN]["minute"] is None


def test_e3_la_separacion_da_un_numero_y_no_una_promesa():
    found = an.the_core_route_activated()
    stale = found["staleness_at_availability"]
    assert stale["since_the_specimen_min"] == found["available_at_min"] - found["drawn_at_min"] > 0
    assert stale["since_it_was_available_min"] == 0 and stale["it_is_not_available_yet"] is False
    gap = found["truth_minus_known_at_availability"]
    assert abs(gap["difference"]) > 0, gap
    assert gap["truth_now"] != gap["the_number_read"]


def test_e4_tener_ruta_no_es_tener_autoridad():
    problems = route.authority_problems()
    assert problems and problems[0].startswith(route.THE_ROUTE_IS_NOT_A_READER)
    # Las demás se REENVÍAN del sitio de escritura en vez de copiarse.
    assert problems[1:] == laboratory_site.authority_problems()
    assert laboratory_site.grants_authority_over(("hemoglobin_g_dl",)) is False


def test_e5_una_lectura_nunca_escribe():
    item = route.reading("hemoglobin_g_dl", value=7.0, drawn_at_min=1, available_at_min=6, engine="core")
    state = {"observable": {"sbp": 90}, "family_state": {"hemoglobin": 7.0}}
    written = route.write(state, [item])
    before = repr(sorted(written.items(), key=str))
    assert route.read(written, "hemoglobin_g_dl") is not None
    assert route.read(written, "lactate_mmol_l") is None
    assert repr(sorted(written.items(), key=str)) == before
    assert state == {"observable": {"sbp": 90}, "family_state": {"hemoglobin": 7.0}}


def test_e6_la_ruta_no_importa_el_nucleo_ni_la_aplicacion():
    import ast
    source = (an.RAIZ / "laboratory_route" / "__init__.py").read_text(encoding="utf-8")
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            names.add(str(node.module or "").split(".")[0])
    assert names == {"__future__", "types", "typing", "laboratory_site"}, names
    # El texto del módulo SÍ nombra `clinical_core/` —para decir que no lo toca—, así que lo que se comprueba es la
    # superficie de importación y no una coincidencia de cadena, que aquí diría lo contrario de lo que pasa.
    assert "import clinical_core" not in source and "from clinical_core" not in source


# == f · lo que esto NO es: una sustitución =======================================================================
@pytest.mark.parametrize("case_id", an.CASES)
def test_f1_el_centinela_demuestra_que_el_heredado_sigue_gobernando_el_laboratorio(case_id):
    """El método ya verificado, reusado sobre el canal de laboratorio: el número sigue al centinela."""
    found = an.the_legacy_still_governs_the_laboratory(case_id)
    assert found["the_number_followed_the_sentinel"] is True, found
    assert found["what_the_resident_reads_spiked"] == an.LAB_SENTINEL
    assert found["what_the_resident_reads_clean"] != an.LAB_SENTINEL
    assert found["verdict"] == "THE_LEGACY_FAMILY_ENGINE"


def test_f2_las_seis_pruebas_causales_se_responden_una_por_una_y_cuatro_no_se_cumplen():
    found = an.substitution_checklist()
    assert found["six_proofs"] == list(an.SIX_PROOFS)
    verdicts = {name: found[name]["holds"] for name in an.SIX_PROOFS}
    assert sum(1 for value in verdicts.values() if value is True) == 2, verdicts
    assert sum(1 for value in verdicts.values() if value is False) == 2, verdicts
    assert sum(1 for value in verdicts.values() if value is None) == 2, verdicts
    assert verdicts["el heredado dejó de gobernarlo"] is False
    assert verdicts["sus lectores usan ese valor"] is False
    for name in an.SIX_PROOFS:
        assert str(found[name]["evidence"]).strip(), name
    assert found["verdict"] == "THE_LABORATORY_DOMAIN_IS_NOT_SUBSTITUTED"


def test_f3_ningun_modulo_raiz_lee_la_region_todavia():
    """Si algún día uno la leyera, esta prueba falla y obliga a rehacer la cuenta de las seis."""
    import pathlib
    import laboratory_site as site
    readers = [path.name for path in sorted(an.RAIZ.glob("*.py"))
               if not path.name.startswith("test_") and site.REGION_KEY in path.read_text(encoding="utf-8")]
    assert readers == [], readers
    assert isinstance(pathlib.Path(an.RAIZ), pathlib.Path)
