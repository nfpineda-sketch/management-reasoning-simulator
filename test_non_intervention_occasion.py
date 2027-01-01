"""Las pruebas de la ocasión de la tercera casilla, cada afirmación con su control.

Lo que protegen, en orden de importancia:

* **A** · que la ocasión **escrita** la cumplan sólo los turnos de información, medido jugando la página real, y que
  ninguna de las cuatro maneras de declarar una no-intervención la cumpla;
* **B** · que el libro de órdenes sí lleve la forma estructural de una no-intervención declarada, con su clase;
* **C** · que las dos mitades de la justificación escrita se midan por separado, y que el veredicto sobreviva por
  una razón distinta de la escrita;
* **D** · que ninguna de las ocho piezas nombre una ruta de captura, de modo que la cifra publicada de cobertura no
  puede moverse;
* **E** · que nada de esta capa sea un puntaje y que no escriba nada.
"""
from __future__ import annotations

import copy

import non_intervention_capture as ni
import test_non_intervention_occasion_analysis as nio
from curricular_chain import contextual_opportunities as co


# -- A. la ocasión escrita, sobre el encuentro real ----------------------------------------------------------------
def test_a1_la_ocasion_escrita_la_cumplen_solo_los_turnos_de_informacion(monkeypatch):
    found = nio.the_occasion_as_written(monkeypatch)
    assert found["turns_that_meet_the_occasion_as_written"] > 0, "si no la cumpliera ninguno, no habría qué medir"
    assert (found["of_those_that_are_information_turns"]
            == found["turns_that_meet_the_occasion_as_written"]), found
    assert set(found["the_activity_kinds_that_meet_it"]) <= set(nio.INFORMATION_ACTIVITIES), found


def test_a2_ninguna_manera_de_declarar_una_no_intervencion_cumple_la_ocasion_escrita(monkeypatch):
    found = nio.the_occasion_as_written(monkeypatch)
    assert found["declared_non_intervention_turns"] == len(nio.WAYS_OF_DECLARING_A_NON_INTERVENTION)
    assert found["of_those_that_meet_the_occasion"] == 0, found


def test_a3_las_dos_rutas_sin_orden_son_las_dos_unicas_que_la_aplicacion_tiene():
    """Control estructural de `test_a1`: que sean sólo ésas no es del encuentro jugado, es de la aplicación.

    `app.spend_clinical_time` es el único sitio que escribe un turno sin libro de órdenes, y se llama con dos
    etiquetas. Se mide sobre la fuente, no sobre un comentario.
    """
    import ast
    import pathlib
    source = pathlib.Path("app.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    llamadas = [node for node in ast.walk(tree)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "spend_clinical_time"]
    assert llamadas, "la aplicación ya no llama a spend_clinical_time: la medición de a1 cambió de sitio"
    escritores = [node for node in ast.walk(tree)
                  if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                  and node.func.id == "record_information_activity"]
    assert len(escritores) == 1, "hay más de un escritor de turnos sin libro de órdenes"


def test_a4_control_un_turno_de_ordenes_nunca_cumple_la_ocasion(monkeypatch):
    """Control de `test_a2`: la regla sí distingue algo, no devuelve False siempre."""
    turno = {"orders": [], "decision_time_min": 10, "response_time_min": 20}
    assert ni.ordered_nothing(turno) and ni.clock_moved(turno)
    con_orden = {"orders": [{"order_id": "o1"}], "decision_time_min": 10, "response_time_min": 20}
    assert not (ni.ordered_nothing(con_orden) and ni.clock_moved(con_orden))


# -- B. dónde aterriza una no-intervención declarada ---------------------------------------------------------------
def test_b1_las_cuatro_aterrizan_como_una_espera_con_su_clase(monkeypatch):
    found = nio.where_a_declared_non_intervention_lands(monkeypatch)
    assert found["turns"] == len(nio.WAYS_OF_DECLARING_A_NON_INTERVENTION)
    assert found["every_turn_carries_exactly_one_order"], found
    assert found["every_order_is_a_wait"], found
    assert found["order_classes"] == ("reassessment",), found


def test_b2_y_por_eso_ninguna_cumple_la_ocasion_escrita(monkeypatch):
    found = nio.where_a_declared_non_intervention_lands(monkeypatch)
    assert found["none_of_them_meets_the_occasion_as_written"], found


# -- C. la premisa escrita, medida por mitades ---------------------------------------------------------------------
def test_c1_las_dos_mitades_estan_citadas_de_la_declaracion_y_no_parafraseadas(monkeypatch):
    found = nio.the_premise_of_the_verdict(monkeypatch)
    assert [item["quoted_in_the_declaration"] for item in found["halves"]] == [True, True], found


def test_c2_ninguna_de_las_dos_mitades_se_sostiene(monkeypatch):
    found = nio.the_premise_of_the_verdict(monkeypatch)
    assert found["halves_that_hold"] == (), found
    assert len(found["halves_that_do_not"]) == 2, found


def test_c3_el_veredicto_sobrevive_por_una_razon_distinta_de_la_escrita(monkeypatch):
    found = nio.the_premise_of_the_verdict(monkeypatch)
    assert found["verdict_as_declared"] == "A_CAPTURE_FIELD_IS_JUSTIFIED"
    assert found["the_verdict_itself_survives"] is True
    assert "PALABRAS" in found["why_the_verdict_survives"]
    primera = found["halves"][0]
    assert primera["what_is_still_nowhere_else"], "lo que sigue sin estar en ningún campo tiene que decirse"


def test_c4_la_oportunidad_medida_es_la_que_el_modulo_declara():
    assert ni.OPPORTUNITY in co.CAPTURE_VERDICT
    assert co.CAPTURE_VERDICT[ni.OPPORTUNITY]["verdict"] == "A_CAPTURE_FIELD_IS_JUSTIFIED"


# -- D. las ocho piezas y las rutas de captura ----------------------------------------------------------------------
def test_d1_ninguna_de_las_ocho_piezas_nombra_una_ruta_de_captura():
    found = nio.pieces_and_the_capture_paths()
    assert found["pieces"] == 8
    assert found["capture_paths"] == 3, found["the_capture_paths"]
    assert found["pieces_whose_fields_name_a_capture_path"] == 0, found


def test_d2_las_tres_rutas_se_derivan_de_la_capa_curricular_y_no_se_teclean():
    import curricular_view as cv
    for cabeza in nio.capture_paths_in_the_record():
        assert cabeza in cv.READABLE, cabeza
    assert set(nio.capture_paths_in_the_record()) <= set(nio.CAPTURE_HEADS)


def test_d3_control_el_registro_si_lleva_las_tres(monkeypatch):
    """Control de `test_d1`: que ninguna pieza las nombre no es que el registro no las tenga."""
    import clinical_trace as ct
    turno = {"orders": [], "decision_time_min": 10, "response_time_min": 20,
             "state_before": {}, "state_after": {}}
    paso = ct.read([copy.deepcopy(turno)])["steps"][0]
    for cabeza in nio.capture_paths_in_the_record():
        assert cabeza in paso, cabeza
        # las palabras del residente están ahí, directamente o bajo el elemento del encuadre que las cuelga
        rama = paso[cabeza]
        assert "words" in rama or any("words" in dict(hijo) for hijo in rama.values()
                                      if isinstance(hijo, dict)), cabeza


# -- F. la corrección muerde en las dos direcciones -----------------------------------------------------------------
def test_f1_la_correccion_deja_de_ofrecer_donde_ofrecia_mal_y_ofrece_donde_no_ofrecia(monkeypatch):
    found = nio.the_corrected_occasion(monkeypatch)
    assert found["module_version"] == "NI-2", found
    assert found["information_turns_that_stop_being_offered"] == found["offered_as_written"] > 0, found
    assert found["wait_turns_that_start_being_offered"] > 0, found
    assert found["offered_after_the_correction"] == found["wait_turns_that_start_being_offered"], found


def test_f2_un_turno_de_informacion_se_rechaza_con_su_razon_propia():
    info = {"orders": [], "execution_status": "information", "activity_kind": "history_question",
            "decision_time_min": 0, "response_time_min": 2}
    abierta = {ni.GATE_VARIABLE: ni.GATE_ON}
    assert ni.offered_for(info, abierta) is False
    assert ni.why_not(info, "x", 2, abierta) == ni.THE_TURN_OBTAINED_INFORMATION
    assert ni.occasion_class(info) is None


def test_f3_un_turno_cuya_unica_orden_es_una_espera_es_la_otra_clase_de_ocasion():
    espera = {"orders": [{"class": "reassessment", "timing": {"wait": True, "delay_min": 15}}],
              "decision_time_min": 0, "response_time_min": 15}
    abierta = {ni.GATE_VARIABLE: ni.GATE_ON}
    assert ni.occasion_class(espera) == ni.OCCASION_THE_ONLY_ORDER_WAS_A_WAIT
    assert ni.offered_for(espera, abierta) is True
    escrito = ni.record(espera, "Decidí esperar antes de transfundir", minute=15, environ=abierta)
    assert escrito["occasion_class"] == ni.OCCASION_THE_ONLY_ORDER_WAS_A_WAIT


def test_f4_una_orden_terapeutica_sigue_sin_ser_una_no_intervencion():
    """Control de `test_f3`: la puerta no se abrió para cualquier turno con órdenes."""
    tratamiento = {"orders": [{"class": "fluid", "timing": {"wait": False}},
                              {"class": "reassessment", "timing": {"wait": True}}],
                   "decision_time_min": 0, "response_time_min": 15}
    abierta = {ni.GATE_VARIABLE: ni.GATE_ON}
    assert ni.occasion_class(tratamiento) is None
    assert ni.why_not(tratamiento, "x", 15, abierta) == ni.THERE_WERE_ORDERS


def test_f5_los_dos_lectores_que_clinical_trace_llama_no_cambiaron(monkeypatch):
    """`CT-5` llama a `ordered_nothing` y a `clock_moved`, no a `offered_for`: si cambiaran, los registros ya
    sellados cambiarían de digesto. Se mide sobre la fuente del lector, no sobre un comentario."""
    import ast
    import pathlib as _p
    tree = ast.parse(_p.Path("clinical_trace.py").read_text(encoding="utf-8"))
    llamadas = sorted({node.func.attr for node in ast.walk(tree)
                       if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                       and isinstance(node.func.value, ast.Name)
                       and node.func.value.id == "non_intervention_capture"})
    assert llamadas == ["clock_moved", "ordered_nothing"], llamadas


# -- E. las guardas ---------------------------------------------------------------------------------------------
def test_e1_nada_de_esta_capa_es_un_puntaje(monkeypatch):
    assert nio.score_problems(nio.report(monkeypatch)) == []


def test_e2_control_un_numero_que_no_es_un_conteo_se_detecta():
    assert nio.score_problems({"nivel": 3.5}) != []


def test_e3_una_lectura_nunca_escribe(monkeypatch):
    antes = copy.deepcopy(co.CAPTURE_VERDICT)
    nio.report(monkeypatch)
    assert co.CAPTURE_VERDICT == antes


def test_e4_esta_capa_no_mueve_el_censo_de_modulos_raiz():
    import test_physiology_provenance as provenance
    assert provenance.reader_census()["application_root_modules"] == 370
