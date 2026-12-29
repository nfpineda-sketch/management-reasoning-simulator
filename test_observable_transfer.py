"""Las pruebas de la transferencia efectiva del siguiente observable (punto 7 del mandato del 2026-12-29).

Cada bloque comprueba una cosa que el informe afirma, y ninguna se da por buena sin medirla:

* **A** la elección sale del criterio, y el criterio elige también al único dominio que ya se transfirió;
* **B** la vista no cambia nada por omisión, y encendida sigue dando el valor del motor heredado;
* **C** la doble autoridad está impedida por estructura: cada motivo de la compuerta basta por sí solo;
* **D** el paso 6 **no** se cumple, y lo que falta está nombrado y medido, no prometido;
* **E** la condición de retiro está escrita antes de transferir nada;
* **F** el análisis no tiene defectos propios y nada de esto amplía ninguna autoridad.
"""
from __future__ import annotations

import pytest

import perfusion_view as view
import test_observable_transfer_analysis as analysis


# == A · la elección sale del criterio ==========================================================================
def test_a1_el_criterio_elige_tambien_al_unico_dominio_ya_transferido():
    """Un criterio que no eligiera la presión --lo único que de verdad se transfirió-- no serviría para elegir."""
    control = analysis.selection()["the_control_that_validates_the_criterion"]
    assert control["which"] == ("dbp", "map", "sbp")
    assert control["their_arrival_is_exact_everywhere"] is True


def test_a2_el_relleno_capilar_es_la_eleccion_y_el_orden_es_derivado():
    choice = analysis.selection()
    assert choice["the_choice"] == "crt_s"
    assert choice["the_app_calls_it"] == "crt"
    assert choice["ranked"][0] == "crt_s"
    rows = analysis.per_observable()["crt_s"]
    assert rows["cases_whose_arrival_is_exact"] == rows["cases_with_a_declared_arrival"] == 15
    assert rows["the_worst_arrival_jump"] == 0.0
    assert rows["families_where_the_movement_is_the_disease"] == ("acs", "gi_bleed", "pulmonary_embolism")


def test_a3_el_pulso_queda_fuera_por_medicion_y_su_causa_no_se_vuelve_a_medir():
    """El itinerario anterior lo priorizaba por número de familias; su arribo lo descalifica, y eso está cerrado."""
    pulse = analysis.per_observable()["pulse_rate_bpm"]
    assert pulse["cases_whose_arrival_is_exact"] < pulse["cases_with_a_declared_arrival"]
    assert abs(pulse["the_worst_arrival_jump"]) > 50
    assert len(pulse["families_where_the_movement_is_the_disease"]) > len(
        analysis.per_observable()["crt_s"]["families_where_the_movement_is_the_disease"])
    assert any("declaración clínica" in text for text in analysis.CLOSED_AND_NOT_REMEASURED)


def test_a4_el_nombre_del_nucleo_y_el_de_la_aplicacion_no_coinciden_y_se_dice():
    """Es el primer obstáculo propio de este dominio: la presión no lo tuvo."""
    assert analysis.per_observable()["crt_s"]["the_name_differs"] is True
    assert analysis.per_observable()["sbp"]["the_name_differs"] is False
    assert view.CORE_FIELD == "crt_s" and view.LEGACY_FIELD == "crt" and view.FIELDS == ("crt",)
    assert "crt_s" in view.NAME_BRIDGE and "crt" in view.NAME_BRIDGE


def test_a5_el_movimiento_se_distingue_del_decaimiento_hacia_la_basal():
    """`lactate` se mueve en cinco familias y en tres de ellas el movimiento NO es la enfermedad."""
    rows = analysis.per_observable()["lactate"]
    assert len(rows["families_where_it_moves"]) > len(rows["families_where_the_movement_is_the_disease"])


# == B · la vista: por omisión no hay vista =====================================================================
def _state(crt=5.4):
    return {"observable": {"crt": crt, "peripheral_perfusion": "impaired", "extremities": "Cool"}, "sim_time": 30}


def test_b1_apagada_devuelve_el_mismo_objeto_que_el_estado_guarda():
    state = _state()
    value = state["observable"]["crt"]
    for reader in sorted(view.ROUTED_READERS):
        assert view.refill_for(state, reader, environ={}) is value
        assert view.required_refill_for(state, reader, environ={}) is value


def test_b2_levanta_el_mismo_KeyError_que_levantaba_el_observable():
    state = {"observable": {}, "sim_time": 1}
    for environ in ({}, {view.SWITCH: view.MODE_ROUTED}):
        with pytest.raises(KeyError) as error:
            view.required_refill_for(state, "app.py::_vitals_cells", environ=environ)
        assert error.value.args[0] == "crt"


def test_b3_encendida_el_valor_vale_lo_mismo_se_imprime_igual_y_dice_su_motor():
    state = _state(5.4)
    routed = {view.SWITCH: view.MODE_ROUTED}
    value = view.refill_for(state, "app.py::_vitals_cells", environ=routed)
    assert value == 5.4 and str(value) == str(5.4) and f"{value}" == f"{5.4}"
    assert view.engine_of(value) == view.LEGACY_ENGINE
    assert view.provenance_of(value) is None               # el heredado no lleva procedencia: es el estado de hoy
    assert "heredado" in view.says(value)


def test_b4_un_lector_no_enrutado_no_recibe_nada_distinto():
    state = _state()
    routed = {view.SWITCH: view.MODE_ROUTED}
    assert view.refill_for(state, "app.py::management_state_snapshot", environ=routed) is state["observable"]["crt"]


def test_b5_un_secret_no_enciende_la_vista(monkeypatch):
    monkeypatch.setattr(view, "_named_in_secrets", lambda name: True)
    assert view.mode({view.SWITCH: view.MODE_ROUTED}) == view.MODE_OFF


def test_b6_ningun_lector_puede_ver_el_valor_del_nucleo_comun():
    assert view.COMMON_VIEW_READERS == frozenset()
    assert view.UNROUTED_DOMAIN_READERS_REMAIN is True
    for reader in sorted(view.ROUTED_READERS):
        problems = view.common_view_problems(reader)
        assert "no_reader_is_allowed_the_common_view" in problems
        assert "unrouted_domain_readers_remain" in problems


def test_b7_la_comparacion_nunca_devuelve_el_valor_del_nucleo_como_el_del_lector():
    out = view.compare(5.4, 4.9, reader="app.py::_vitals_cells")
    assert out["shown_to_the_reader"] == view.LEGACY_ENGINE and out["certified"] is False
    assert out["difference"] == pytest.approx(-0.5)
    with pytest.raises(view.PerfusionViewError):
        view.compare(5.4, 4.9, reader="app.py::management_state_snapshot")
    with pytest.raises(view.PerfusionViewError):
        view.compare(5.4, None, reader="app.py::_vitals_cells")
    with pytest.raises(view.PerfusionViewError):                       # un motor que no trae valor
        view.compare(5.4, 4.9, reader="app.py::_vitals_cells",
                     declares=(view.LEGACY_ENGINE, view.COMMON_CORE_SHADOW, view.CERTIFIED_AUTHORITY))


def test_b8_la_vista_no_importa_nada_del_repositorio():
    """Como `physiology_view`: si importara el núcleo o la capa de la Fase 3 sería un cruce nuevo."""
    import ast
    import pathlib
    source = pathlib.Path(view.__file__).read_text(encoding="utf-8")
    imported = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert imported <= {"__future__", "os", "types", "typing", "streamlit"}, sorted(imported)


def test_b9_los_cortes_copiados_dicen_que_vienen_del_motor_heredado():
    """Una constante con procedencia del heredado se declara. No se presenta como magnitud del núcleo."""
    assert "family_engine" in view.LADDER_PROVENANCE
    assert "no están validadas clínicamente" in view.LADDER_PROVENANCE
    assert view.labels_for(2.0) == {"peripheral_perfusion": "preserved", "extremities": "Warm"}
    assert view.labels_for(5.4) == {"peripheral_perfusion": "impaired", "extremities": "Cool"}
    assert view.labels_for(7.5) == {"peripheral_perfusion": "critical", "extremities": "Cold"}
    assert view.labels_for(None) is None


def test_b10_las_etiquetas_del_motor_heredado_son_las_que_el_motor_escribe():
    """La escalera copiada reproduce lo que `family_engine` puso en el estado de un encuentro real."""
    import family_engine                                               # noqa: F401 - se usa por el encuentro
    import pilot_acceptance as acceptance
    encounter = acceptance.Encounter("gi_bleed_57m")
    observable = dict(encounter.state["observable"])
    derived = view.labels_for(observable["crt"])
    assert derived["peripheral_perfusion"] == observable["peripheral_perfusion"]


# == C · la doble autoridad, impedida por estructura ============================================================
def test_c1_hoy_ninguna_escritura_puede_ocurrir_y_una_bien_formada_tampoco():
    before, after = _state(5.4), {"observable": {"crt": 4.2, **view.labels_for(4.2)}, "sim_time": 30}
    problems = view.write_problems(before, after, value=4.2)
    assert problems, "una escritura del valor común no puede estar permitida hoy"
    assert view.may_write(before, after, value=4.2) is False
    assert view.NO_GRANT in problems
    assert any(item.startswith(view.SEALED_READERS) for item in problems)


def test_c2_cada_motivo_de_la_compuerta_muerde_por_si_solo(monkeypatch):
    """Quitar los dos motivos permanentes deja ver que los otros cuatro siguen negando por su cuenta."""
    monkeypatch.setattr(view, "no_authority_names_this_domain", lambda: False)
    monkeypatch.setattr(view, "UNROUTED_CONSEQUENTIAL", ())
    before = _state(5.4)
    good = {"observable": {"crt": 4.2, **view.labels_for(4.2)}, "sim_time": 30}
    assert view.write_problems(before, good, value=4.2) == []          # el control positivo: sin los dos, pasa
    outside = {"observable": {"crt": 4.2, "sbp": 70, **view.labels_for(4.2)}, "sim_time": 30}
    assert any(item.startswith(view.OUTSIDE_THE_DOMAIN) for item in view.write_problems(before, outside, value=4.2))
    # 3,0 s cruza el corte de 3,5: las etiquetas del número anterior ya no son las de éste
    stale = {"observable": {"crt": 3.0, "peripheral_perfusion": "impaired", "extremities": "Cool"}, "sim_time": 30}
    assert any(item.startswith(view.LABELS_NOT_REDERIVED) for item in view.write_problems(before, stale, value=3.0))
    low = {"observable": {"crt": 1.4, **view.labels_for(1.4)}, "sim_time": 30}
    assert any(item.startswith(view.OUTSIDE_THE_CLAMP) for item in view.write_problems(before, low, value=1.4))
    bad = {"observable": {"crt": None}, "sim_time": 30}
    assert any(item.startswith(view.NOT_A_NUMBER) for item in view.write_problems(before, bad, value=None))


def test_c3_una_diferencia_de_centesimas_puede_cambiar_la_palabra_de_la_pantalla():
    """Es la razón por la que «la diferencia es pequeña» no es «no cambia nada»."""
    divergence = view.label_divergence(5.40, 5.34)      # la misma diferencia, lejos de un corte
    assert divergence["perfusion_word_changes"] is False
    crossing = view.label_divergence(5.52, 5.46)
    assert abs(crossing["gap_seconds"]) < 0.1
    assert crossing["perfusion_word_changes"] is True
    assert crossing["a_small_number_can_change_a_word"] is True
    assert crossing["legacy_labels"]["peripheral_perfusion"] == "severely impaired"
    assert crossing["common_labels"]["peripheral_perfusion"] == "impaired"


def test_c4_los_dos_motores_ni_siquiera_comparten_el_rango():
    """El heredado recorta el relleno a [2, 8] y el núcleo no: medido sobre un encuentro real con cuatro unidades."""
    assert view.LEGACY_DISPLAY_CLAMP == (2.0, 8.0)
    before = _state(2.0)
    low = {"observable": {"crt": 1.4, **view.labels_for(1.4)}, "sim_time": 30}
    assert any(item.startswith(view.OUTSIDE_THE_CLAMP) for item in view.write_problems(before, low, value=1.4))
    # Y que eso pasa de verdad, no en un ejemplo: el brazo de cuatro unidades existe por esto.
    below = analysis.double_authority()["3_the_two_engines_do_not_even_share_a_range"][
        "minutes_below_the_legacy_clamp"]
    assert any(count > 0 for count in below.values()), below
    assert below["gi_bleed_72f|four_units_of_blood"] > 0


def test_c6_el_motor_heredado_ya_se_contradice_consigo_mismo_por_el_redondeo():
    """Hallazgo de paso, y la razón por la que la palabra se mide LIKE FOR LIKE.

    `family_engine._surface` deriva la palabra del relleno SIN redondear y muestra el número redondeado a un
    decimal. Con 5,49 s la pantalla dice «5.5 s» y «impaired», y 5,5 s en su propia escalera es «severely
    impaired». Es un defecto del motor heredado, está en un módulo sellado y aquí se declara, no se repara.
    """
    found = analysis.double_authority()["0_a_defect_of_the_legacy_engine_found_on_the_way"]
    counts = found["minutes_where_the_legacy_word_contradicts_its_own_number"]
    assert any(value > 0 for value in counts.values()), counts
    assert "sellado" in found["whose_defect_it_is"]
    # Y la razón por la que importa: comparar contra la palabra escrita daría un número mayor que el real.
    rows = analysis.engine_agreement()["gi_bleed_57m|untreated"]
    assert len(rows["minutes_where_the_word_changes"]) < len(
        rows["minutes_where_the_legacy_word_contradicts_its_own_number"])


def test_c5_la_doble_autoridad_se_mide_antes_de_impedirse():
    measured = analysis.double_authority()
    assert measured["1_the_numbers_contradict_each_other"]["worst_gap_seconds"] is not None
    assert measured["2_a_small_number_changes_a_displayed_word"]["minutes_where_the_word_changes"]
    assert measured["the_gate_that_prevents_it"]["may_write_is_false_today"] is True
    assert measured["the_gate_that_prevents_it"]["a_well_formed_write_is_still_refused"]


# == D · el paso 6: lo que decide si esto cuenta ================================================================
def test_d1_la_vista_la_importan_modulos_del_tiempo_de_ejecucion_y_no_solo_las_pruebas():
    """Una capa que sólo importan las pruebas no es una transferencia."""
    import ast
    import pathlib
    root = pathlib.Path(view.__file__).resolve().parent.parent
    importers = []
    for path in sorted(root.glob("*.py")):
        if path.name.startswith("test_") or path.name == "conftest.py":
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:                                            # pragma: no cover
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import) and any(a.name == "perfusion_view" for a in node.names):
                importers.append(path.name)
                break
    assert "app.py" in importers, importers


def test_d2_el_texto_visible_es_identico_con_la_vista_apagada_y_encendida(monkeypatch):
    """El procedimiento ANTES/DESPUÉS en su parte determinista: las pantallas reales, los mismos caracteres.

    Seis estados, los dos idiomas, la rejilla entera y la dirección de la respuesta de perfusión. Medido aparte
    contra el árbol base (commit `cca6c42b`): la salida es **byte por byte idéntica** antes del cambio, después con
    la vista apagada y después con la vista encendida. La parte de navegador del procedimiento **no** se corrió.
    """
    import app
    snapshot = {"sim_time_min": 15, "sbp": 88, "dbp": 54, "map": 65, "hr": 124, "spo2": 97,
                "respiratory_rate": 26, "work_of_breathing": "Normal", "crt": 5.4, "extremities": "Cool",
                "mental_status": "Alert", "respiratory_support": "Room air",
                "peripheral_perfusion": "impaired", "pulse_present": True}
    state = {"observable": dict(snapshot), "sim_time": 15}
    variants = (snapshot,
                {**snapshot, "crt": None},                               # «Not measured»
                {**snapshot, "pulse_present": False},                    # «Not measurable»
                {**snapshot, "crt": 8.0, "extremities": "Cold", "peripheral_perfusion": "critical"},
                {**snapshot, "crt": 2, "extremities": "Warm", "peripheral_perfusion": "preserved"},
                {**snapshot, "extremities": None})

    def render(variant):
        own = {"observable": dict(variant), "sim_time": 15}
        return (app._vitals_cells(variant, "en", state=own),
                app._vitals_cells(variant, "es", state=own),
                app._vitals_grid_html(variant, "live", state=own),
                app._perfusion_response_direction(
                    {"state_before": {"observable": {**variant, "crt": 5.4, "sbp": 88}},
                     "state_after": {"observable": {**variant, "crt": 3.0, "sbp": 100}}}))

    monkeypatch.delenv(view.SWITCH, raising=False)
    off = [render(variant) for variant in variants]
    monkeypatch.setenv(view.SWITCH, view.MODE_ROUTED)
    on = [render(variant) for variant in variants]
    assert off == on
    assert ("CRT · EXTREMITIES", "5.4 s · Cool") in app._vitals_cells(snapshot, "en", state=state)


def test_d3_el_paso_seis_no_se_cumple_y_lo_que_falta_esta_nombrado():
    step = analysis.step_six()
    assert step["met"] is False
    missing = step["what_is_missing_exactly"]
    assert len(missing) == 5
    for item in missing:
        assert item["what"] and item["measured"] and item["whose_decision"]
    assert any("active_core_certified" in item["measured"] for item in missing)
    assert any("sellados" in item["measured"] for item in missing)
    assert "NO puede llegar hoy a la pantalla" in step["the_honest_sentence"]


def test_d4_todos_los_lectores_que_un_encuentro_ejecuta_estan_sellados():
    """El obstáculo propio de este dominio: no es caro enrutarlos, es imposible en esta etapa."""
    executed = analysis.executed_readers()
    assert executed["executed_count"] >= 4
    assert executed["all_of_them_are_sealed"] is True
    assert "family_engine.py::_surface" in executed["sealed_among_them"]
    assert "family_engine.py::_perfusion_is_recovered" in executed["sealed_among_them"]


def test_d5_el_censo_de_este_dominio_es_mas_barato_que_el_de_la_presion():
    census = analysis.reader_census()
    assert census["perfusion"]["sites"] < census["pressure_control"]["sites"]
    assert census["perfusion"]["reads"] < census["pressure_control"]["reads"]
    assert census["pressure_control"]["fields"] == ("sbp", "dbp", "map")   # el control de fidelidad
    # El lector más barato del censo YA está enrutado, así que no lo lee directamente y el censo no lo ve: la
    # disjunción es la prueba de que el enrutado ocurrió, y la fuente dice que pide el valor por la vista.
    routed = census["perfusion"]["routed_and_therefore_absent"]
    assert routed["app.py::_perfusion_response_direction"]["asks_the_view_by_its_own_name"] is True
    assert "app.py::_perfusion_response_direction" not in census["perfusion"][
        "cheapest_screen_sites_with_no_dependents"]


def test_d6_el_primer_lote_sale_del_censo_y_no_de_un_gusto():
    census = analysis.reader_census()["perfusion"]
    routed, eligible = census["routed_and_therefore_absent"], set(census["cheapest_screen_sites_with_no_dependents"])
    assert set(view.BATCH_A) <= set(routed) | eligible
    assert all(row["asks_the_view_by_its_own_name"] for row in routed.values()), routed
    assert not (set(view.ROUTED_READERS) & eligible), "un lector enrutado no puede seguir leyendo el dominio"
    assert set(view.FIRST_BATCH) == set(view.ROUTED_READERS)
    assert "926fb2ce" in census["the_censuses_are_of_the_tree_as_it_is_now"]


# == E · el retiro del heredado =================================================================================
def test_e1_la_condicion_de_retiro_esta_escrita_antes_de_transferir_nada():
    retirement = analysis.retirement()
    assert retirement["executed"] is False and retirement["measured_in_advance"] is True
    assert retirement["the_unit_of_retirement"] == "el observable, no la familia"
    assert len(retirement["the_two_equalities"]) == 2
    patients = retirement["over_which_patients"]
    assert len(patients["all"]) == 15
    assert len(patients["where_the_core_moves_it_by_its_disease"]) + \
           len(patients["where_the_core_leaves_it_still"]) == 15
    assert "redondeado" in retirement["the_condition"]["equality_to_prove"]


def test_e2_la_condicion_dice_lo_que_NO_cuenta():
    assert "la igualdad se demuestra sobre pacientes" in analysis.retirement()["what_would_not_count"]


# == F · el análisis y sus límites ==============================================================================
def test_f1_el_analisis_no_tiene_defectos_propios():
    assert analysis.problems() == []


def test_f2_el_paso_cuatro_no_se_declara_cumplido_porque_la_magnitud_no_esta_decidida():
    steps = analysis.the_eight_steps()
    assert steps["4_its_response_to_interventions"]["met"] is None
    assert "D5" in steps["4_its_response_to_interventions"]["how"]
    coherent = analysis.the_response_is_coherent()
    for label in ("committed_default", "ratified_snapshot"):
        assert coherent[label]["every_effect_shortens_or_leaves_the_refill"] is True
        assert coherent[label]["two_units_beat_one_beat_crystalloid_beat_oxygen"] is True
        assert coherent[label]["the_two_cases_agree_within_seconds"] == 0.0
    assert "D5" in coherent["the_open_question"]


def test_f3_el_relleno_no_contradice_a_los_demas_observables():
    out = analysis.consistency_with_the_other_observables()
    assert out["cases_checked"] == 15 and out["violations"] == ()


def test_f4_nada_de_esto_amplia_ninguna_autoridad():
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert view.COMMON_VIEW_READERS == frozenset()
    assert view.no_authority_names_this_domain() is True
    assert view.engine_of_state({"observable": {"crt": 4.0}}, "crt") == view.LEGACY_ENGINE
    assert len(view.what_this_view_does_not_do()) == 6
    assert len(analysis.what_this_does_not_do()) == 7
