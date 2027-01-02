"""Las ocho métricas del punto 6 del mandato: que estén las ocho, separadas, y que ninguna cuente lo prohibido."""
from __future__ import annotations

import pytest

import test_integration_metrics_analysis as met


@pytest.fixture(scope="module")
def eight() -> dict:
    return met.the_eight()


def test_a1_estan_las_ocho_y_ninguna_mas(eight):
    """El punto 6 nombra ocho. Ni siete --juntar dos vuelve a mover el denominador-- ni nueve sin decirlo."""
    assert len(met.THE_EIGHT) == 8 and len(set(met.THE_EIGHT)) == 8
    faltan = [name for name in met.THE_EIGHT if name not in eight]
    assert faltan == [], faltan


def test_a2_no_hay_una_cifra_unica_que_las_sume(eight):
    """Lo que el punto 6 viene a impedir: que ocho cifras se conviertan otra vez en un porcentaje de progreso."""
    assert "there_is_no_single_figure" in eight
    prohibidas = [name for name in eight
                  if name in ("total", "percentage", "integration_percentage", "progress", "score")]
    assert prohibidas == [], prohibidas


def test_a3_cada_metrica_trae_su_procedencia(eight):
    """Una cifra sin procedencia no es medible: alguien la copió. Se exige en las ocho, no en el documento."""
    for name in met.THE_EIGHT:
        row = eight[name]
        assert isinstance(row, dict), name
        assert str(row.get("provenance") or "").strip(), name


def test_b1_la_sala_y_el_encuentro_no_se_contienen(eight):
    """Medido, no supuesto: hay campos del motor que la sala no nombra y campos de la sala que nunca viajan."""
    enc = eight["encounter_fields"]
    assert enc["written_by_the_engine_and_not_named_by_the_room"], enc
    assert enc["named_by_the_room_and_never_in_the_state"], enc
    # y por eso las dos cifras se miden sobre el MISMO encuentro y minuto, para que sean comparables
    assert enc["measured_on"] == eight["room_fields"]["measured_on"]


def test_b2_la_cifra_de_la_sala_es_la_efectiva_y_el_techo_va_aparte(eight):
    """El `7 / 17` es hipotético y el punto 33 prohíbe contar una etiqueta sin gobernar su fuente."""
    sala = eight["room_fields"]
    assert sala["governed_by_the_core_today"] == f"{len(sala['which_ones'])} / {sala['denominator']}"
    assert sala["ceiling_if_the_reading_path_carried_it"] != sala["governed_by_the_core_today"]
    assert "techo" in sala["what_the_number_is_not"]


def test_b3_el_brazo_sin_capa_se_declara_y_no_se_presenta_como_la_cifra_con_capa(eight):
    """El 0 del brazo heredado es 0 por construcción: decirlo es la diferencia entre medir y aparentar."""
    enc = eight["encounter_fields"]
    assert enc["this_arm_has_no_substitution_layer"] is True
    aparte = enc["with_the_layer_installed_measured_elsewhere"]
    assert aparte["count"] == "3 / 24" and aparte["which_ones"] == ("sbp", "dbp", "map")
    assert str(aparte["provenance"]).strip() and str(aparte["why_not_here"]).strip()


def test_c1_registrar_un_adaptador_no_cuenta_como_integracion(eight):
    """Punto 33, literal: «No contabilices como integración fisiológica … Registrar adaptadores»."""
    assert eight["adapters_registered"]["count"] >= eight["adapters_certified"]["count"]
    assert "inventario" in eight["adapters_registered"]["what_the_number_is_not"]
    assert "adaptadores registrados" in eight["never_counted"]


def test_c2_una_sustitucion_exige_las_seis_pruebas_causales(eight):
    """Punto 31: ni una etiqueta de procedencia, ni una coincidencia numérica, ni una sobrescritura."""
    sust = eight["mechanisms_effectively_substituted"]
    assert sust["six_of_six"] is True
    assert "centinela" in sust["provenance"]
    # y lo que NO llegó a las seis va nombrado aparte, con cuántas pasó
    medido = met.mechanisms()["measured_but_not_substitutions"]
    assert any("2 de 6" in str(value) for value in medido.values()), medido


def test_c3_ejecutable_en_sombra_no_es_gobernada(eight):
    """Seis familias corren el núcleo sin autoridad: lo que el residente ve lo calcula el motor heredado."""
    corribles = eight["families_runnable_on_the_core"]
    assert corribles["count"] == len(corribles["which_ones"])
    assert "no es" in corribles["what_the_number_is_not"]


def test_d1_la_condicion_de_cierre_del_mandato_es_cero_y_se_dice(eight):
    """Punto 35: el objetivo mínimo es la PRIMERA familia íntegramente gobernada. Hoy son cero.

    Esta prueba no pide que la cifra sea cero: pide que **sea la medida** y que venga con la familia más cercana y
    su fracción, para que nadie la lea como «casi lista». El día que una familia lo esté, la cifra sube y esta
    prueba sigue verde; lo que no puede pasar es que suba sin que la fracción la respalde.
    """
    entera = eight["families_wholly_governed"]
    assert entera["count"] == len(entera["which_ones"])
    cerca = entera["the_closest_one"]
    assert cerca["family"] and "/" in cerca["governed"]
    gobernados, _, total = cerca["governed"].partition(" / ")
    assert int(gobernados) < int(total), cerca
    assert "punto 35" in entera["why_it_matters"]


def test_d2_lo_prohibido_esta_declarado_y_no_solo_prometido(eight):
    """Las ocho prohibiciones del punto 6 y del 33 viajan en la salida, no en la prosa de un documento."""
    for frase in ("interfaz", "documentación", "pruebas", "mecanismos transitorios",
                  "sobrescribir resultados del heredado"):
        assert frase in eight["never_counted"], frase
