"""Las seis pruebas causales del punto 31: una sola definición, aplicada igual a cada dominio."""
from __future__ import annotations

import pytest

import test_causal_substitution_analysis as cs


def test_a1_son_seis_y_estan_en_el_orden_del_mandato():
    assert len(cs.THE_SIX) == 6 and len(set(k for k, _ in cs.THE_SIX)) == 6
    # la cuarta es la que separa una sustitución de una sobrescritura: su sitio no es decorativo
    assert cs.THE_SIX[3][0] == "THE_LEGACY_STOPPED_GOVERNING_IT", cs.THE_SIX


def test_a2_ningun_veredicto_sin_procedencia():
    """Sin esto el registro sería una opinión: una celda puede decir que no pasa, pero no puede callar por qué."""
    assert cs.problems() == [], cs.problems()


@pytest.mark.parametrize("dominio", sorted(cs.VERDICTS))
def test_a3_cada_dominio_declara_las_seis(dominio):
    fila = cs.score(dominio)
    assert fila["what"].strip()
    assert len(fila["which"]) + len(fila["missing"]) == 6, fila


def test_b1_una_sustitucion_exige_las_seis_y_hoy_solo_una_las_pasa():
    """La cifra 3 de las ocho métricas del punto 6, con esta definición y no con otra.

    La prueba no fija el número: deriva que los dominios que pasan las seis son exactamente los que `score()` marca
    como sustitución. El día que otro dominio las pase, la cifra sube y esta prueba sigue verde.
    """
    sustituciones = cs.substitutions()
    for nombre, fila in cs.all_scores().items():
        assert (nombre in sustituciones) == fila["is_a_substitution"], nombre
        if fila["is_a_substitution"]:
            assert fila["passes"] == "6 / 6" and fila["the_legacy_stopped_governing_it"], fila


def test_b2_pasar_cinco_sin_la_cuarta_no_es_estar_cerca():
    """El punto 31, literal: «No cuentes como sustitución … una sobrescritura». Un dominio que pasa todo MENOS que
    el heredado dejó de gobernarlo es precisamente una sobrescritura, así que no se cuenta ni como casi."""
    for nombre, fila in cs.all_scores().items():
        if not fila["the_legacy_stopped_governing_it"]:
            assert not fila["is_a_substitution"], nombre


def test_c1_el_cuello_de_botella_se_deriva_y_no_se_afirma():
    """El hallazgo de unificar: 9 celdas en rojo, 2 problemas distintos."""
    b = cs.the_bottleneck()
    assert b["domains_that_are_not_substitutions"] >= 2, b
    assert b["common_to_all"] == ("ITS_READERS_USE_THAT_VALUE", "THE_LEGACY_STOPPED_GOVERNING_IT"), b
    assert b["how_many_distinct_problems"] < b["celdas_en_rojo"], b
    assert "una concesión resuelve dos de las seis" in b["what_it_does_not_mean"]


def test_c2_la_ambiguedad_de_la_sexta_esta_declarada_y_no_resuelta_en_silencio():
    """Es la razón medida de que tres líneas informaran cifras que no eran comparables."""
    a = cs.THE_SIXTH_IS_AMBIGUOUS
    assert len(a["the_two_readings"]) == 2 and a["adopted"] in a["the_two_readings"]
    assert a["cells_still_measured_by_their_own_line"], a
    assert a["what_this_costs"].strip()


def test_c3_lo_prohibido_por_el_punto_31_esta_nombrado():
    for frase in ("una mera etiqueta de procedencia", "una coincidencia numérica", "una sobrescritura"):
        assert frase in cs.NEVER_A_SUBSTITUTION, frase
