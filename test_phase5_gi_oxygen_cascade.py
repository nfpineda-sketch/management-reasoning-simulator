"""C-D3: la saturación, el contenido y la entrega quedan DISTINTOS, y la saturación no se toca.

Lo que protege:
  * que las tres cantidades se lean por separado y **digan cosas distintas** del mismo minuto;
  * que la SpO₂ sea exactamente la de llegada en todos los minutos de todos los cursos, por tres vías
    independientes: el módulo no declara contribuidor, la serie no se mueve, y el único canal que podría moverla
    —el agua pulmonar— vale cero y se lee;
  * que las cinco cantidades de la cadena del agotamiento estén separadas, y que la consecuencia de heredar la
    reserva de extracción neutra esté **medida y nombrada**, no descubierta dentro de otra decisión;
  * que el contraste entre los dos canales del mismo agotamiento —la carga ácida y el lactato— esté medido, que
    caminar la banda declarada **no** lo resuelva, y que la alternativa de mecanismo esté medida y **no adoptada**.

Lo que no protege: ninguna magnitud está calibrada, ninguna posición de banda está elegida y la alternativa del
término de producción del lactato **no se adopta**: sería una enmienda de `clinical_core/derived.py`.
"""
from __future__ import annotations

from test_lineage_gate import lineage_gate  # noqa: F401  (el portón del linaje, evaluado en la corrida)

import pytest

import test_gi_oxygen_cascade as ox

CASES = ox.CASES


# -- A. las tres cantidades son tres ----------------------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_a1_las_tres_cantidades_dicen_cosas_distintas_del_mismo_minuto(case_id):
    """El varón sin tratar, a las dos horas: la saturación 0,0 %, el contenido −1,42 % y la entrega −33,93 %."""
    said = ox.separation(case_id, "untreated")
    assert said["saturation_change_pct"] == 0.0
    assert said["content_change_pct"] < 0.0
    assert said["delivery_change_pct"] < said["content_change_pct"]
    assert said["the_three_disagree"] is True


@pytest.mark.parametrize("case_id", CASES)
def test_a2_la_entrega_cae_casi_toda_por_el_flujo_y_eso_es_C_D7(case_id):
    """La pérdida de sangre apenas mueve la hemoglobina (C-D7), así que el contenido explica una fracción pequeña.

    No es un fallo de C-D3: es la consecuencia **medida** de una limitación que ya está declarada, y por eso se
    reporta como reparto y no como un contenido «que no funciona».
    """
    said = ox.separation(case_id, "untreated")
    share = said["share_of_the_delivery_change"]
    assert share["from_the_flow"] > share["from_the_content"]
    assert share["from_the_content"] < 0.10


@pytest.mark.parametrize("case_id", CASES)
def test_a3_la_transfusion_sube_el_contenido_sin_tocar_la_saturacion(case_id):
    """La separación en el sentido útil: lo que repone transporte mueve el contenido y deja la saturación quieta."""
    said = ox.separation(case_id, "transfusion")
    assert said["content_change_pct"] > 0.0
    assert said["saturation_change_pct"] == 0.0


@pytest.mark.parametrize("case_id", CASES)
def test_a4_el_vasopresor_solo_no_repone_contenido(case_id):
    """Control negativo: el tono no fabrica capacidad de transporte. El contenido no mejora con vasopresor solo."""
    assert ox.separation(case_id, "vasopressor")["content_change_pct"] <= 0.0


# -- B. la saturación no se modifica ------------------------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_b1_la_saturacion_es_la_de_llegada_en_todos_los_minutos_de_todos_los_cursos(case_id):
    said = ox.the_saturation_is_never_written(case_id)
    assert said["writes_spo2"] is False
    for course_name, row in said["per_course"].items():
        assert row["equals_the_arrival_saturation"], (course_name, row["distinct_saturation_values"])
        assert len(row["distinct_saturation_values"]) == 1, (course_name, row)


@pytest.mark.parametrize("case_id", CASES)
def test_b2_el_unico_canal_que_la_movería_vale_cero_y_se_lee(case_id):
    """El agua pulmonar es cero en esta familia: se comprueba leyéndola, no suponiéndola."""
    said = ox.the_saturation_is_never_written(case_id)
    for course_name, row in said["per_course"].items():
        assert row["lung_water_is_zero_everywhere"], (course_name, row["distinct_lung_water_values"])


@pytest.mark.parametrize("case_id", CASES)
def test_b3_el_error_que_se_evito_esta_cuantificado(case_id):
    """Lo que el monitor habría mostrado si la saturación hubiera seguido al contenido: una hipoxemia inventada."""
    said = ox.the_saturation_is_never_written(case_id)
    for course_name, row in said["what_bending_it_would_have_shown"].items():
        if row["content_rel"] < 1.0:
            assert row["saturation_a_bent_channel_would_show"] < row["saturation_the_monitor_shows"], (course_name, row)
    assert set(said["rejected"]) == {"spo2_tracks_the_content", "spo2_tracks_the_delivery"}


def test_b4_el_estudio_no_declara_ningun_contribuidor_ni_lo_lee_ningun_adaptador():
    """Sin contribuidor no hay por dónde escribir una observable, y nada registrado lo lee."""
    import dataclasses
    assert ox.READ_BY_ANY_REGISTERED_ADAPTER is False
    assert ox.CLINICALLY_APPROVED is False
    contributors = [name for name, value in vars(ox).items()
                    if isinstance(value, type) and dataclasses.is_dataclass(value)]
    assert contributors == [], contributors


# -- C. la cadena del agotamiento ---------------------------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_c1_las_cinco_cantidades_estan_separadas(case_id):
    said = ox.extraction_chain(case_id)
    assert said["the_five_quantities"] == ("demand_index", "delivery_index", "required_extraction",
                                           "extraction_reserve_available", "exhaustion")
    rows = ox.cascade(case_id, "untreated")
    for row in rows:
        for name in said["the_five_quantities"]:
            assert row[name] is not None


@pytest.mark.parametrize("case_id", CASES)
def test_c2_la_reserva_neutra_deja_inalcanzable_el_estado_compensado_y_se_nombra(case_id):
    """Hallazgo medido, y es `F-2`, de otra línea: con la reserva en 1,0 no hay estado intermedio y el paciente
    entra `CRITICAL` en el minuto 0. Este estudio lo mide y dice de quién es la decisión; no la toma."""
    said = ox.extraction_chain(case_id)
    assert said["reserve_is_the_neutral_value"] is True
    assert said["compensated_state_is_reachable"] is False
    assert said["supply_ratio"]["untreated"]["arrival"] < 1.0
    assert "F-2" in said["whose_decision_the_reserve_is"]


@pytest.mark.parametrize("case_id", CASES)
def test_c3_la_reanimacion_agota_menos_y_el_deterioro_agota_mas(case_id):
    """La dirección del agotamiento, que es lo que la cadena tiene que ordenar bien."""
    treated = ox.cascade(case_id, "combined")
    untreated = ox.cascade(case_id, "untreated")
    assert treated[-1]["exhaustion"] < untreated[-1]["exhaustion"]
    assert untreated[-1]["exhaustion"] > untreated[0]["exhaustion"]


# -- D. los dos canales del mismo agotamiento ----------------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_d1_la_carga_acida_y_el_lactato_se_mueven_en_direcciones_opuestas_al_reanimar(case_id):
    """Hallazgo material: uno lee el flujo y el otro el stock, y en el paciente reanimado se contradicen."""
    said = ox.two_channels_of_one_exhaustion(case_id)
    treated = said["courses"]["combined"]
    assert treated["exhaustion_reaches_zero_at_minute"] is not None
    assert treated["acid_burden"]["change_pct"] < 0.0
    assert treated["lactate"]["change_pct"] > 0.0
    assert treated["they_move_in_opposite_directions"] is True
    assert said["why"]["acid_burden_reads"].endswith("(a flow)")
    assert said["why"]["lactate_reads"].endswith("(a stock)")


@pytest.mark.parametrize("case_id", CASES)
def test_d2_ninguna_posicion_de_la_banda_declarada_cumple_los_dos_anclajes(case_id):
    """Caminar la banda no resuelve la dirección: es un problema de mecanismo, no de constante."""
    said = ox.lactate_band_walk(case_id)
    assert said["band"] == [45.0, 120.0, 240.0]
    assert said["committed_position"] == 240.0
    assert said["any_position_meets_both"] is False
    low = next(row for row in said["positions"] if row["lactate_clearance_tau_min"] == 45.0)
    high = next(row for row in said["positions"] if row["lactate_clearance_tau_min"] == 240.0)
    assert low["meets"]["treated_falls_in_one_hour"] is True
    assert low["meets"]["untreated_keeps_rising"] is False
    assert high["meets"]["treated_falls_in_one_hour"] is False
    assert high["meets"]["untreated_keeps_rising"] is True


@pytest.mark.parametrize("case_id", CASES)
def test_d3_la_alternativa_de_mecanismo_cumple_los_dos_y_NO_se_adopta(case_id):
    """Producir el lactato desde el déficit del minuto cumple los dos anclajes. Queda medida y sin adoptar."""
    said = ox.flow_driven_alternative(case_id)
    assert said["adopted"] is False
    assert "amendment" in said["would_be"]
    assert said["meets_both"] is True
    assert said["courses"]["combined"]["change_at_60_pct"] < 0.0
    assert said["courses"]["untreated"]["change_at_60_pct"] > 0.0


@pytest.mark.parametrize("case_id", CASES)
def test_d4_la_alternativa_no_cambia_el_minuto_cero(case_id):
    """Por construcción: la ganancia es la que deja el exceso de llegada en equilibrio con el déficit de llegada."""
    said = ox.flow_driven_alternative(case_id)
    arrival = ox.cascade(case_id, "untreated")[0]["lactate"]
    for course_name, row in said["courses"].items():
        assert abs(row["arrival"] - arrival) < 1e-6, (course_name, row["arrival"], arrival)


# -- E. el estudio entero corre y dice lo que es ---------------------------------------------------------------------
def test_e1_los_hallazgos_se_pueden_leer_enteros():
    said = ox.findings()
    assert said["study"] == ox.STUDY_ID
    assert said["writes_spo2"] is False
    assert set(said["cascade"]) == set(CASES)
    assert set(said["cascade"]["gi_bleed_57m"]) == set(ox.COURSES)
