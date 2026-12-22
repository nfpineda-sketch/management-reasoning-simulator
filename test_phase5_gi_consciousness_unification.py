"""C-D4: la lectura unificada de la consciencia, con procedencia en cada minuto y sin perder las otras dos.

Lo que protege:
  * que la lectura del encuentro sea **una**, y que cada minuto diga **de dónde salió**;
  * que unificar **no borre** las otras dos: siguen al lado, minuto a minuto, porque el registro preserva lo
    ejecutado y limpiar una pantalla no elimina evidencia;
  * que las tres lecturas sean tres **medidas**, no por declaración: la hipótesis de que la Enmienda 2 absorbía la
    escalera se midió y resultó falsa, y la prueba fija el resultado medido y no la hipótesis;
  * que el reparto de la divergencia contra la sala esté medido en las dos direcciones, porque una lectura que se
    queda **más corta** que la de hoy es un riesgo distinto de una que va más profundo;
  * que nada de esto cambie lo que el residente ve y que la limitación de la consciencia bajo tono siga **abierta**.

Lo que no protege: ninguna lectura está elegida por la persona docente (`CHOSEN_BY_FACULTY` es None), ninguna
magnitud está calibrada y no hay autoridad de consciencia ni semántica terminal.
"""
from __future__ import annotations

from test_lineage_gate import lineage_gate  # noqa: F401  (el portón del linaje, evaluado en la corrida)

import pytest

import test_gi_consciousness_unification as u

CASES = u.CASES


# -- A. una sola lectura, con procedencia -------------------------------------------------------------------------
def test_a1_el_experimento_declara_una_lectura_y_no_la_elige_por_la_persona_docente():
    assert u.UNIFIED in u.READINGS
    assert u.CHOSEN_BY_FACULTY is None
    assert u.CHANGES_WHAT_THE_RESIDENT_SEES is False
    assert set(u.KEPT_AS_RECORD) == set(u.READINGS) - {u.UNIFIED}


@pytest.mark.parametrize("case_id", CASES)
def test_a2_cada_minuto_dice_de_donde_salio_su_nivel(case_id):
    for course_name in u.COURSES:
        for row in u.unified_series(case_id, course_name):
            assert row["provenance"] == u.UNIFIED, (course_name, row)
            assert row["word"] == u.WORD_OF[row["level"]]


def test_a3_las_tres_lecturas_declaran_que_pueden_y_que_no_pueden_representar():
    for name, row in u.READINGS.items():
        assert set(row) == {"source", "driver", "cannot_represent"}, name
        assert row["cannot_represent"]


def test_a4_un_caso_o_curso_fuera_del_estudio_falla_cerrado():
    with pytest.raises(u.NotPartOfThisStudy):
        u.unified_series("gi_bleed_57m", "something_else")
    with pytest.raises(u.NotPartOfThisStudy):
        u.unified_series("another_case", "untreated")


# -- B. nada se pierde ---------------------------------------------------------------------------------------------
@pytest.mark.parametrize("case_id", CASES)
def test_b1_las_otras_dos_lecturas_siguen_minuto_a_minuto(case_id):
    said = u.nothing_is_lost(case_id)
    for course_name, row in said["per_course"].items():
        assert row["every_minute_declares_its_provenance"] is True, course_name
        assert row["every_minute_keeps_the_other_two"] is True, course_name
        assert row["room_minutes_present"] == row["minutes"], (course_name, row)


# -- C. las tres son tres, medido ------------------------------------------------------------------------------------
def test_c1_la_enmienda_no_absorbe_la_escalera_y_la_escalera_llega_mas_profundo():
    """Hipótesis refutada por la medición: en el varón sin tratar las dos lecturas del núcleo difieren en 90 de 121
    minutos y la escalera llega a un nivel más profundo que el mecanismo."""
    said = u.the_three_readings_are_three("gi_bleed_57m")
    assert said["the_two_core_readings_differ"] is True
    assert said["the_ladder_goes_deeper_than_the_mechanism"] is True
    untreated = said["per_course"]["untreated"]
    assert untreated["minutes_that_differ"] > 0
    assert untreated["ladder_range"][1] > untreated["mechanism_range"][1]
    assert "does NOT absorb" in said["says"]


# -- D. la divergencia contra la sala, en las dos direcciones ----------------------------------------------------------
def test_d1_el_reparto_de_la_divergencia_esta_medido_en_las_dos_direcciones():
    """Y el hallazgo que cambia el signo de lo que midió E4: bajo la configuración conjunta el mecanismo se queda
    corto en la mayoría de los minutos que difieren, no al revés."""
    said = u.divergence_against_the_room("gi_bleed_57m")
    assert said["minutes_shallower_than_the_room"] > said["minutes_deeper_than_the_room"]
    assert said["minutes_deeper_than_the_room"] > 0
    assert said["the_room_never_passes_drowsy"] is True


def test_d2_la_sala_nunca_pasa_de_somnoliento_en_ningun_curso():
    for case_id in CASES:
        said = u.divergence_against_the_room(case_id)
        assert said["the_room_never_passes_drowsy"] is True, case_id


def test_d3_la_paciente_de_72_no_mueve_ninguna_de_las_tres_y_eso_queda_dicho():
    """Limitación residual ya declarada en D4, medida aquí sobre las tres lecturas a la vez."""
    said = u.divergence_against_the_room("gi_bleed_72f")
    for course_name, row in said["per_course"].items():
        assert row["worst_unified_level"] == 0, (course_name, row)
        assert row["worst_room_level"] == 0, (course_name, row)
    assert said["minutes_deeper_than_the_room"] == 0
    assert said["minutes_shallower_than_the_room"] == 0


# -- E. la limitación bajo tono sigue abierta ---------------------------------------------------------------------------
def test_e1_el_vasopresor_solo_empeora_la_lectura_unificada_y_la_limitacion_sigue_abierta():
    said = u.under_vasopressor("gi_bleed_57m")
    assert said["vasopressor_is_worse_than_nothing"] is True
    assert said["limitation"] == "CONSCIOUSNESS_UNDER_TONE_UNRESOLVED"
    assert said["limitation_state"].startswith("OPEN")


def test_e2_el_estudio_no_lo_lee_ningun_adaptador_registrado_ni_ninguna_pantalla():
    import pathlib
    import re
    assert u.READ_BY_ANY_REGISTERED_ADAPTER is False
    pattern = re.compile(r"test_gi_consciousness_unification")
    offenders = [path.name for path in pathlib.Path(".").glob("*.py")
                 if not path.name.startswith("test_") and pattern.search(path.read_text(encoding="utf-8"))]
    assert offenders == [], offenders
