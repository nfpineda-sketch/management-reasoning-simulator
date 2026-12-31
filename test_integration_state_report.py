"""Las ocho categorías del punto 8. Mandato del 2026-12-29.

Ninguna prueba aquí cambia nada: fija que el informe no pueda decir más de lo medido.
"""

from __future__ import annotations

import pytest

import test_integration_state_report_analysis as s


def test_a1_las_ocho_categorias_estan_y_no_tienen_defectos():
    assert s.report_problems() == []
    data = s.report()
    for name in s.CATEGORIES:
        assert name in data, name
    assert len(s.CATEGORIES) == 8


def test_b1_las_dos_cifras_que_el_mandato_contrasta():
    numbers = s.headline_numbers()
    assert numbers["execution_coverage_percent"] == 80.6
    assert numbers["effective_substitution_percent"] == 6.5
    assert numbers["the_gap_in_cases"] == 23


def test_b2_ningun_caso_esta_sostenido_integramente_por_el_nucleo():
    """Ni siquiera los dos de GI: seis de sus nueve observables siguen en el motor heredado."""
    data = s.report()
    assert data["cases_held_entirely_by_the_core"]["count"] == 0
    assert "ninguno" in data["cases_held_entirely_by_the_core"]["note"]
    assert data["cases_with_partial_authority"]["count"] == 2
    assert "seis del motor heredado" in data["cases_with_partial_authority"]["why_partial"]


def test_b3_ningun_mecanismo_experimental_se_ha_retirado():
    data = s.report()["experimental_mechanisms_retired"]
    assert data["count"] == 0
    assert data["the_procedure_exists_in_form"] is True
    assert data["the_procedure_is_proven"] is False, "no se declara probado sin haberlo probado"


def test_c1_la_cobertura_curricular_lleva_su_correccion_de_alcance():
    data = s.report()["curricular_coverage_and_opportunities"]
    assert data["families_with_none"] == ("asthma", "opioid")
    assert data["families_with_all_eleven"] == ()
    assert "no necesitan un observable" in data["the_criterion_was_corrected"]
    assert "TD-602" in data["structured_opportunity_declaration"]


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_c2_la_certificacion_pendiente_es_la_que_bloquea_la_brecha():
    data = s.report()["certifications_done_and_pending"]
    # `TD-1050` (2026-12-31): antes `== "PHASE2_AMENDMENT_7"`. Pin al miembro más nuevo del linaje (`TD-1000`): lo
    # rompió la Enmienda 8, que otra línea abrió, sin que la brecha ni lo que la bloquea cambiaran. La forma que no
    # envejece comprueba que el informe nombre el miembro ACTIVO y que ese miembro esté **en** el linaje; el estado y
    # la condición que bloquea siguen siendo igualdades exactas, abajo.
    import runtime_shadow as rs_
    assert data["active_lineage"] == rs_.CORE_LINEAGE[-1].version_id
    assert data["active_lineage"] in {version.version_id for version in rs_.CORE_LINEAGE}
    assert data["active_status"] == "CANDIDATE"
    assert "phase2_digest" in data["pending"]
    assert "20 celdas" in data["pending"]


def test_d1_la_siguiente_transferencia_esta_medida_y_no_prometida():
    data = s.report()["the_next_transfer"]
    assert data["observable"] == "pulse_rate_bpm"
    assert data["ready_cases"] == ("gi_bleed_57m", "gi_bleed_72f")
    assert data["blocked_cases"] == 6
    assert data["checks_met"] == 3 and data["of_checks"] == 6


def test_d2_el_motor_heredado_sigue_siendo_la_unica_autoridad():
    data = s.report()["remaining_legacy_dependencies"]
    assert data["flag"] is False
    assert data["cases_fully_dependent"] == 31
    assert data["cells_still_legacy"] == 51, "de las 54 celdas, 51 las sigue produciendo el heredado"
