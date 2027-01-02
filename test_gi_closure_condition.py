"""Fija la condición de cierre de la familia GI del punto 19.

Lo que estas pruebas protegen: que la condición sea **decidible** y que no pueda declararse cumplida sin
medición. Una sola de ellas bastaría para volver a hacerla una impresión si se debilitara.
"""
from __future__ import annotations

import inspect

import pytest

import test_gi_closure_condition_analysis as g


def test_a1_el_censo_no_tiene_problemas():
    assert g.problems() == [], g.problems()


def test_a2_las_siete_situaciones_del_punto_19_estan_declaradas_con_su_palabra():
    assert len(g.THE_SEVEN_SITUATIONS) == 7
    esperadas = {"deterioro", "recuperación", "tratamiento parcial", "tratamiento tardío",
                 "tratamiento combinado", "control de la fuente", "desenlaces desfavorables"}
    assert {palabra for _, palabra in g.THE_SEVEN_SITUATIONS} == esperadas


def test_b1_cada_situacion_declara_como_se_decide():
    assert set(g.HOW_EACH_ONE_IS_DECIDED) == set(g.SITUATION_KEYS)
    for clave, criterio in g.HOW_EACH_ONE_IS_DECIDED.items():
        assert criterio.strip() and len(criterio) > 25, clave


def test_b2_ningun_criterio_mira_el_titulo_del_escenario():
    """El defecto que el segundo sucesor tuvo que declarar fue justamente un título que prometía un paso que el
    curso no alcanzaba. Clasificar por el título lo repetiría."""
    lectores = (g.situations_of, g._series, g._executed_actions, g._treatment_classes,
                g._first_treatment_minute)
    for fn in lectores:
        fuente = inspect.getsource(fn)
        assert '"title"' not in fuente and "'title'" not in fuente, fn.__name__
    junto = "".join(inspect.getsource(fn) for fn in lectores)
    assert '"series"' in junto and '"timeline"' in junto
    assert '"executed"' in junto, "una acción no ejecutada no es un tratamiento"


def test_c1_el_conjunto_leido_es_el_segundo_sucesor_y_no_se_regenera():
    censo = g.census()
    assert censo["scenarios"] == 20
    assert "SUCCESSOR_2" in censo["record"]
    assert censo["record_digest"], "el registro sellado debe traer su digesto"


def test_c2_la_cobertura_se_mide_y_no_se_declara():
    censo = g.census()
    cubiertas, sin_cubrir = set(censo["covered"]), set(censo["uncovered"])
    assert cubiertas | sin_cubrir == set(g.SITUATION_KEYS)
    assert not (cubiertas & sin_cubrir)
    for clave in censo["covered"]:
        assert censo["coverage"][clave], clave


def test_c3_las_dos_situaciones_que_faltan_al_paquete_docente_son_las_medidas_hoy():
    """Hallazgo material: el conjunto preparado para revisión docente no contiene ninguna trayectoria que pida
    control definitivo de la fuente, ni ninguna cuyo primer tratamiento llegue tarde. Si algún día las contiene,
    esta prueba debe cambiarse A LA VEZ que el conjunto, y no antes."""
    censo = g.census()
    assert set(censo["uncovered"]) == {"LATE_TREATMENT", "SOURCE_CONTROL"}
    assert censo["coverage"]["SOURCE_CONTROL"] == ()
    assert censo["coverage"]["LATE_TREATMENT"] == ()


def test_c4_esas_dos_si_ocurren_en_los_desenlaces_del_control_de_la_fuente():
    """Y por eso R1 se cumple mientras el paquete docente sigue incompleto: el material existe, comprobado con
    los once invariantes, y está fuera del paquete."""
    sc = g.source_control_census()
    assert sc["trajectories"] == 10
    assert len(sc["coverage"]["SOURCE_CONTROL"]) == 10
    assert len(sc["coverage"]["LATE_TREATMENT"]) == 10
    assert sc["in_the_faculty_review_set"] is False


def test_c5_las_dos_formas_de_registro_tienen_cada_una_su_lector():
    """Mezclarlas en un solo lector habría obligado a inventar una línea de tiempo donde sólo hay un calendario."""
    import inspect
    del_conjunto = inspect.getsource(g.situations_of)
    del_desenlace = inspect.getsource(g.situations_of_an_outcome)
    assert '"timeline"' not in del_desenlace and '"markers"' not in del_desenlace
    assert "controlled_at" not in del_conjunto
    assert set(g.situations_of_an_outcome([])) == set(g.SITUATION_KEYS)


def test_c6_el_hueco_del_paquete_docente_no_se_confunde_con_el_requisito():
    hueco = g.closure_verdict()["situations_missing_from_the_faculty_review_set"]
    assert set(hueco["which_ones"]) == {"LATE_TREATMENT", "SOURCE_CONTROL"}
    assert hueco["where_they_do_occur"] == g.SOURCE_CONTROL_STUDY
    assert len(hueco["why_this_is_not_the_same_as_R1"]) > 120


def test_d1_la_familia_no_esta_cerrada_y_cada_requisito_trae_su_medicion():
    veredicto = g.closure_verdict()
    assert veredicto["closed"] is False
    assert veredicto["requirements_open"], "si no queda ninguno abierto, «no cerrada» sería incoherente"
    assert set(veredicto["requirements"]) == {clave for clave, _ in g.CLOSURE_REQUIREMENTS}
    for clave, fila in veredicto["requirements"].items():
        assert isinstance(fila["met"], bool), clave
        assert fila["measured"].strip(), clave
        assert fila["provenance"].strip(), clave
        if not fila["met"]:
            assert fila["missing"], f"{clave} abierto y sin decir qué le falta"


def test_d2_un_requisito_cumplido_no_puede_tener_faltantes():
    for clave, fila in g.closure_verdict()["requirements"].items():
        if fila["met"]:
            assert not fila["missing"], clave


def test_d3_la_condicion_de_cierre_no_es_la_certificacion_verde():
    """El punto 35 lo dice literalmente. Ningún requisito puede ser «las pruebas pasan»."""
    for clave, texto in g.CLOSURE_REQUIREMENTS:
        bajo = texto.lower()
        assert "prueba" not in bajo or "causales" in bajo, clave
        assert "certifica" not in bajo and "verde" not in bajo, clave


def test_e1_el_requisito_que_ata_esta_nombrado_y_es_uno_de_los_abiertos():
    veredicto = g.closure_verdict()
    assert veredicto["the_binding_one"] in veredicto["requirements_open"]
    assert len(veredicto["why_it_binds"]) > 80


def test_e2_el_acoplamiento_de_dos_criterios_propios_esta_declarado():
    """Honestidad de la medición: la misma ausencia produce dos cifras, y eso se dice."""
    assert g.COUPLED_CRITERIA.get("UNFAVOURABLE_OUTCOMES") == "SOURCE_CONTROL"
    censo = g.census()
    assert len(censo["coverage"]["UNFAVOURABLE_OUTCOMES"]) == censo["scenarios"]
    assert censo["coverage"]["SOURCE_CONTROL"] == ()


def test_e3_lo_que_no_queda_establecido_se_enumera():
    assert len(g.WHAT_THIS_DOES_NOT_ESTABLISH) >= 4
    junto = " ".join(g.WHAT_THIS_DOES_NOT_ESTABLISH).lower()
    assert "docente" in junto and "clínicamente" in junto


def test_f1_cubrir_una_situacion_no_concede_nada():
    """Control: ninguna salida de esta capa puede afirmar autoridad, validación ni aprobación."""
    import json
    texto = json.dumps({"c": g.census(), "v": g.closure_verdict()}, default=str).lower()
    for prohibida in ("validado clínicamente", "aprobado para residentes", "autoridad concedida",
                      "clinically validated", "approved for residents"):
        assert prohibida not in texto, prohibida


def test_g1_cada_requisito_declara_sobre_que_fuentes_se_mide():
    """Defecto propio, cazado y cerrado: R1 se midió sobre dos fuentes y R4 sobre una sola, de modo que el mismo
    veredicto usaba dos varas. Declarar la fuente de cada fila lo hace visible en vez de dejarlo al lector."""
    for clave, fila in g.closure_verdict()["requirements"].items():
        assert fila.get("measured_over"), clave
        assert all(isinstance(f, str) and f.strip() for f in fila["measured_over"]), clave


def test_g2_los_requisitos_sobre_trayectorias_miran_las_dos_fuentes():
    """Los que preguntan por trayectorias —R1 y R4— no pueden mirar sólo el conjunto de revisión: las diez del
    control de la fuente son material de GI igual de real y ya comprobado."""
    requisitos = g.closure_verdict()["requirements"]
    for clave in ("R1_THE_SEVEN_SITUATIONS_ARE_COVERED", "R4_THE_ENCOUNTERS_ARE_COMPLETE"):
        assert g.SOURCE_CONTROL_STUDY in requisitos[clave]["measured_over"], clave


def test_g3_la_disyuncion_de_la_frontera_esta_medida_y_no_supuesta():
    b = g.what_passes_the_boundary()
    assert b["the_review_set"]["are_encounters"] is True
    assert b["the_review_set"]["pass_the_boundary"] is False
    assert b["the_source_control_outcomes"]["are_encounters"] is False
    assert b["the_source_control_outcomes"]["pass_the_boundary"] is True
    for nombre, fila in b["the_source_control_outcomes"]["per_outcome"].items():
        assert fila["horizon_min"] >= 120, nombre
        assert fila["interventions"] == fila["steps_given"] == fila["decision_points"] == 0, nombre


def test_g4_lo_que_cerraria_r4_no_es_una_decision_de_implementacion():
    """Honestidad sobre el límite: la barrera que termina el encuentro en la frontera la puso una decisión
    docente, y levantarla no está entre lo que esta línea puede decidir."""
    texto = g.what_passes_the_boundary()["what_would_close_r4"]
    assert "decisión docente" in texto and "implementación" in texto
