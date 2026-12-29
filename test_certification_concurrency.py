"""Las dos líneas de verificación. Punto 1 del mandato del 2026-12-29.

Ninguna prueba aquí cambia el flujo, lanza una certificación ni cancela una.
"""

from __future__ import annotations

import pytest

import test_certification_concurrency_analysis as c


def test_a1_la_configuracion_no_tiene_defectos():
    assert c.concurrency_problems() == []


def test_b1_el_grupo_lleva_el_candidato_y_cae_en_la_rama_cuando_no_lo_hay():
    """Primera barrera: dos certificaciones de candidatos distintos nunca comparten grupo."""
    config = c.concurrency()
    assert config["the_group_carries_the_candidate_sha"]
    assert config["the_group_falls_back_to_the_branch"]
    assert "inputs.candidato || github.ref" in config["group_expression"]


def test_b2_solo_el_empuje_cancela():
    """Segunda barrera: aunque dos ejecuciones compartieran grupo, un dispatch no cancela a nadie."""
    config = c.concurrency()
    assert config["only_a_push_cancels"]
    assert not config["cancel_is_unconditional"], \
        "si esto se vuelve `true`, una certificación formal puede cancelarse por un commit de desarrollo"


def test_b3_cada_barrera_protege_sola():
    lines = c.the_two_lines()
    assert lines["each_barrier_protects_alone"] is True
    assert len(lines["the_two_barriers"]) == 2
    assert lines["development_verification"]["cancels_superseded"] is True
    assert lines["formal_certification"]["cancels_superseded"] is False


def test_c1_la_evidencia_medida_corrige_el_informe_anterior():
    """**Lo cancelado fueron pushes, no certificaciones.**

    El informe del mismo día dijo que cada candidato nuevo cancelaba la certificación del anterior y nombró tres
    canceladas. Las tres eran de evento `push`, y cancelarlas es su función. Ningún `workflow_dispatch` fue
    cancelado, y dos seguían corriendo mientras los pushes se cancelaban entre sí.
    """
    evidence = c.MEASURED_EVIDENCE
    assert evidence["dispatch_runs_cancelled"] == ()
    assert len(evidence["cancelled_runs_were_all_pushes"]) == 3
    for run in evidence["cancelled_runs_were_all_pushes"]:
        assert run["event"] == "push", run
    assert len(evidence["dispatch_runs_still_running_while_pushes_cancelled"]) == 2


def test_d1_lo_que_la_separacion_no_cubre_esta_dicho():
    """Porque una separación que se presenta como total y no lo es, engaña."""
    gaps = c.what_the_separation_does_not_cover()
    assert len(gaps) == 4
    assert any("a mano" in text for text in gaps), "una persona puede detener una certificación, y debe poder"
    assert any("tampoco se deduplican" in text for text in gaps)
    assert any("no es una cancelación por concurrencia" in text for text in gaps)


def test_d2_esta_capa_no_toca_nada():
    nots = c.what_this_does_not_do()
    assert any("no cambia la configuración" in text for text in nots)
    assert any("no toca el candidato en certificación" in text for text in nots)


def test_e1_el_informe_queda_ligado_a_las_cuatro_cosas():
    """«que cada informe quede ligado al candidato exacto, entorno, configuración y manifiesto correspondiente»."""
    binding = c.report_binding()
    assert all(binding.values()), {k: v for k, v in binding.items() if not v}
    # candidato
    assert binding["the_tree_is_checked_against_the_candidate"]
    assert binding["the_artifact_is_named_after_the_candidate"]
    # entorno
    assert binding["the_consolidated_record_carries_the_environment"]
    assert binding["the_summary_names_the_runner"]
    # configuración
    assert binding["the_summary_names_the_fragments"]
    assert binding["the_summary_names_the_preview"], "la vista previa cambia el resultado y debe constar"
    # manifiesto
    assert binding["an_incomplete_reconciliation_fails_the_run"]


def test_e2_el_resumen_ya_no_borra_el_entorno():
    """El defecto que halló esta revisión: había que bajarse el artefacto para saber dónde se certificó."""
    assert c.report_binding()["the_summary_no_longer_drops_the_environment"]


def test_e3_el_entorno_nunca_lleva_valores_de_variables():
    """Mostrarlo en el resumen no puede filtrar un secreto: lleva NOMBRES de variables, nunca valores."""
    assert c.report_binding()["the_environment_carries_names_never_values"]
