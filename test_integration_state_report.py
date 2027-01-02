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


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL, leido SIEMPRE sobre el estado real y
# nunca a traves de la vista previa de certificacion. La marca `real_core_lineage` es la adaptacion declarada del
# precedente (Enmiendas 3, 4 y 5), no una compuerta aflojada: bajo ella este control pasa en las dos direcciones y
# sigue mordiendo si la condicion que afirma se falsea.
#
# *[2027-01-01, `TD-2551`: **INVERTIDO**, no borrado.]* Lo que afirmaba --«la certificacion pendiente es la que
# bloquea la brecha»-- dejo de ser cierto al certificarse la octava, que es la promocion que el apartado 4 del
# mandato ordeno. Lo que protege no cambia: que el informe diga de la brecha **lo que se mide**, y no una frase fija.
# Queda mas estricto que antes, porque ahora exige las dos caras --que la condicion del linaje no bloquee ninguna
# celda Y que la brecha siga bloqueada, por el alcance de la concesion-- y porque el texto que lee ya no es un
# literal escrito a mano.
@pytest.mark.real_core_lineage
def test_c2_la_certificacion_pendiente_es_la_que_bloquea_la_brecha():
    """*[2027-01-01, `TD-2551`]* El nombre guarda el pasado: esto **era** lo que bloqueaba la brecha. Hoy la
    condición del linaje no bloquea ninguna celda, y lo que se exige es que el informe lo diga midiéndolo. El nombre
    no se cambia porque dos listas publicadas y un registro sellado lo nombran como el nodo que falló en una corrida
    real, y reescribirlo falsearía esa evidencia."""
    data = s.report()["certifications_done_and_pending"]
    # `TD-1050` (2026-12-31): antes `== "PHASE2_AMENDMENT_7"`. Pin al miembro más nuevo del linaje (`TD-1000`): lo
    # rompió la Enmienda 8, que otra línea abrió, sin que la brecha ni lo que la bloquea cambiaran. La forma que no
    # envejece comprueba que el informe nombre el miembro ACTIVO y que ese miembro esté **en** el linaje; el estado y
    # la condición que bloquea siguen siendo igualdades exactas, abajo.
    import runtime_shadow as rs_
    assert data["active_lineage"] == rs_.CORE_LINEAGE[-1].version_id
    assert data["active_lineage"] in {version.version_id for version in rs_.CORE_LINEAGE}
    from test_core_stage import declared_active_status
    status = declared_active_status()
    assert data["active_status"] == status
    certified = status == "CERTIFIED"
    assert data["gap_cells_blocked_by_the_lineage"] == (0 if certified else 19), data["pending"]
    assert "phase2_digest" in data["pending"]
    predecessors = ("PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7")
    assert data["still_candidate"] == (predecessors if certified else predecessors + (data["active_lineage"],))
    if certified:
        assert "ninguna" in data["pending"] and "ALCANCE de la concesión viva" in data["pending"]
    else:
        assert "bloquea las 19 celdas" in data["pending"]


@pytest.mark.real_core_lineage
def test_c2b_el_control_de_la_inversion_la_frase_vuelve_a_nombrar_la_certificacion_si_el_linaje_bloquea():
    """El control que `test_c2` necesita para seguir midiendo algo: con una brecha bloqueada por el linaje, la
    misma función vuelve a decir que lo pendiente es la certificación. Si `_what_is_pending` ignorara la medición,
    esto se pondría rojo."""
    import runtime_shadow as rs_
    import runtime_shadow_evidence as ev_
    cells = {"x:sbp": {"blocked_by": ["active_core_certified: el núcleo activo no está certificado"]},
             "y:map": {"blocked_by": ["active_core_certified: el núcleo activo no está certificado"]}}
    falsified = s._what_is_pending(cells, ev_, rs_)
    assert "bloquea las 2 celdas de la brecha" in falsified, falsified
    assert "ninguna" not in falsified, falsified
    # Y sobre la brecha REAL dice lo contrario, que es lo que `test_c2` fija.
    import test_authority_transfer_itinerary_analysis as itinerary
    real = s._what_is_pending(itinerary.itinerary(), ev_, rs_)
    from test_core_stage import declared_active_status
    assert real != falsified, real
    assert ("ninguna" in real) == (declared_active_status() == "CERTIFIED"), real
    # Positive control independent of current status: scope, not lineage.
    scope_only = {"x:sbp": {"blocked_by": ["authority_domain: fuera de la concesión"]}}
    assert "ninguna" in s._what_is_pending(scope_only, ev_, rs_)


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
