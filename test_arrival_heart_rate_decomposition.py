"""Las seis cantidades de la frecuencia de llegada. Punto 5 del mandato del 2026-12-29 (`TD-594`).

Ninguna prueba aquí edita el núcleo, elige una constante ni declara una reserva.
"""

from __future__ import annotations

import pytest

import test_arrival_heart_rate_decomposition_analysis as d


def test_a1_los_siete_pacientes_se_miden_y_tienen_mecanismos_distintos():
    assert d.decomposition_problems() == []
    rows = d.measured()
    assert len(rows) == 7
    mechanisms = sorted({row["mechanism"] for row in rows.values() if "error" not in row})
    assert len(mechanisms) == 7, "siete mecanismos distintos, no siete casos de lo mismo"


def test_b1_en_seis_de_siete_el_ritmo_LLEVA_la_frecuencia_observada():
    """**El defecto que el punto 5 nombra**: «la frecuencia observada al ingreso no debe convertirse
    automáticamente en el estado fisiológico basal»."""
    defect = d.the_defect()
    assert defect["how_many_carry_it"] == 6
    assert defect["patients_measured"] == 7
    rows = d.measured()
    for case in defect["the_rhythm_carries_the_observed_rate"]:
        row = rows[case]
        assert row["rate_carried_by_the_rhythm"] == row["observed_rate"], case
        assert row["rhythm_code"] == "sinus", case


def test_b2_el_unico_separado_es_el_bloqueo_y_lo_separa_el_escape():
    """Y es la prueba de que la separación **es posible con lo que ya existe**, no una idea nueva."""
    defect = d.the_defect()
    assert defect["the_two_are_separated"] == ("bradycardia_avb3_78f",)
    row = d.measured()["bradycardia_avb3_78f"]
    assert row["observed_rate"] == 32.0
    assert row["rate_carried_by_the_rhythm"] == 30.0, "la del escape, no la observada"
    assert row["rhythm_code"] == "complete_av_block"
    assert row["output_factor"] == 0.5


def test_c1_las_seis_cantidades_ya_existen_y_ninguna_hace_falta_inventar():
    where = d.where_each_quantity_lives()
    assert set(where) == set(d.QUANTITIES)
    for name, row in where.items():
        assert row["lives_in"], name
    assert where["observed_rate"]["in_how_many"] == 7
    assert where["intrinsic_rate"]["in_how_many"] == 5, "sólo donde la deriva la construcción del punto 2"
    assert where["chronotropic_reserve"]["in_how_many"] == 0, "el campo de la Enmienda 4 existe y nadie lo declara"
    assert where["rhythm_and_conduction"]["in_how_many"] == 1
    assert where["escape_rate"]["in_how_many"] == 1


def test_c2_la_compensacion_simpatica_es_la_unica_sin_campo_propio():
    """Y es justamente la cantidad que separaría la observada del basal."""
    row = d.where_each_quantity_lives()["sympathetic_compensation"]
    assert row["state"] == d.NO_FIELD
    assert row["in_how_many"] == 0
    assert "la que separa observada de basal" in row["note"]


def test_d1_la_solucion_comun_es_estructural_y_no_elige_ninguna_constante():
    """«Busca una solución común» … «No inventes constantes para conseguir cambios visibles.»"""
    solution = d.the_common_solution()
    assert len(solution["the_three_sources_of_the_basal_rate"]) == 3
    assert any("no declarado" in source for source in solution["the_three_sources_of_the_basal_rate"])
    assert len(solution["what_it_does_not_invent"]) == 3
    assert "no depende del diagnóstico" in solution["why_it_is_common"]
    assert "Enmienda 8" in solution["what_blocks_it"], "y por qué no se abre hoy"
    assert solution["so_this_stage_does"] == "medir y proponer, no editar el núcleo"


def test_d2_un_caso_que_no_declara_el_basal_no_recibe_uno_normal():
    """El mismo principio que el mandato fijó para el potasio, aplicado a la frecuencia."""
    assert any("ni normal ni patológico" in source
               for source in d.the_common_solution()["the_three_sources_of_the_basal_rate"])
    assert any("no inventa un basal normal" in text for text in d.what_this_does_not_do())


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_e1_nada_de_esto_toca_el_nucleo_ni_la_autoridad():
    import runtime_shadow as rs
    import runtime_shadow_evidence as evidence
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    # ADAPTADO el 2026-12-31 (`TD-981`). El pin era a `CORE_LINEAGE[-1]`, y un pin al ÚLTIMO miembro cambia de
    # significado en cuanto otra línea abre una etapa: al integrar la OCTAVA enmienda quedó roto, y como `assert`
    # corta en la primera afirmación, la SEGUNDA línea de esta prueba --que es la que debe ponerse en rojo con la
    # vista previa activa, porque entonces el estado se lee CERTIFIED-- dejó de ejecutarse. O sea: este control
    # negativo existía y no podía hacer su trabajo. Lo que la prueba protege es que esta capa no abra ninguna
    # enmienda ni ninguna autoridad, no cuál sea la etapa más nueva del árbol, así que ahora se comprueba que la
    # etapa sobre la que se escribió sigue EN el linaje (nadie la retiró) y se deja intacta la afirmación del
    # estado, que es la que hace de control negativo.
    assert "PHASE2_AMENDMENT_7" in [v.version_id for v in rs.CORE_LINEAGE], "la etapa sobre la que se midió sigue en el linaje"
    # *[2027-01-01, `TD-2550`: **INVERTIDA**.]* El apartado 4 del mandato ordenó certificar la octava, así que el
    # miembro activo ya no se lee `CANDIDATE`. Lo que esta prueba protege --que esta capa no abra ninguna enmienda ni
    # ninguna autoridad-- no depende de CUÁL sea ese estado, sino de que esta capa no lo haya movido: por eso se
    # exige el estado que el registro declara Y que la sexta y la séptima, que nadie certificó, sigan candidatas.
    from test_core_stage import declared_active_status
    status = declared_active_status()
    assert evidence.successor_status(rs.CORE_LINEAGE[-1]) == status
    candidates = ["PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"]
    if status == rs.CANDIDATE:
        candidates.append(rs.CORE_LINEAGE[-1].version_id)
    assert [v.version_id for v in rs.CORE_LINEAGE
            if not evidence._is_the_historical_root(v)
            and evidence.successor_status(v) == "CANDIDATE"] == candidates
    assert any("no edita `clinical_core/`" in text for text in d.what_this_does_not_do())
