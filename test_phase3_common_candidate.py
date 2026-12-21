"""L1.3: el candidato común de la hemorragia digestiva y las veintiocho trayectorias regeneradas.

Lo que protege: que D0 a D6 estén integrados en **una** declaración; que las veinte trayectorias originales se
regeneren sobre ella diciendo **qué pasos no ocurrieron**; que los caminos posteriores al control de la fuente
existan; y que las diez variables sean coherentes a la vez.

Lo que no protege: no es una regeneración a través de la autoridad viva, nada está aprobado ni validado
clínicamente, y D7 sigue siendo una limitación declarada.
"""
from __future__ import annotations

# Esta familia de pruebas sólo tiene sentido con el núcleo activo aceptado por la compuerta de linaje: mientras
# un sucesor está en certificación el núcleo activo es un CANDIDATE, la compuerta lo rechaza —y hace bien— y
# nada de esto puede correr. Se SALTAN en vez de fallar, para no ensuciar una certificación de nivel 3 con un
# fallo que no es un defecto sino el estado declarado de la enmienda.
#
# La condición es el ESTADO REAL del linaje, no una variable de entorno. Mientras lo fue, estas pruebas se
# saltaban en toda corrida que no declarara la vista previa, también con la enmienda ya certificada: 219
# pruebas que no corrían sin que nada lo dijera. Certificada la Enmienda 4 (2026-12-20) corren en cualquier
# corrida, con o sin el complemento de vista previa, y vuelven a saltarse solas en la certificación siguiente.
import pytest


# PHASE2_AMENDMENT_5: el porton va por MARCA y no por `skipif`, porque un `skipif` se evalua al importar el modulo y
# la vista previa de certificacion instala su parche despues: asi estas mediciones se saltaban tambien con la vista
# previa puesta. La garantia no cambia; la comprobacion vive en `conftest._lineage_gated_marker`.
pytestmark = pytest.mark.lineage_gated

import pytest

import test_gi_common_candidate as cc
import test_gi_source_control_stages as stages


# -- A. el candidato es una sola declaración -------------------------------------------------------------------
def test_a1_las_ocho_decisiones_estan_nombradas_en_un_solo_sitio():
    assert set(cc.PARTS) == {"D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"}
    assert "preload" in cc.PARTS["D0"] and "PRESERVED" in cc.PARTS["D1"]
    assert "acid-base" in cc.PARTS["D2"] and "OUT of scope" in cc.PARTS["D3"]
    assert "consciousness" in cc.PARTS["D4"] and "declared limitation" in cc.PARTS["D7"]


def test_a2_el_perfil_y_las_anclas_traen_lo_que_cada_decision_aporta():
    anchors, profile = cc.anchors_for("gi_bleed_57m"), cc.profile()
    assert anchors.preload_fraction is not None and anchors.reference_preload_fraction is not None   # D0
    assert anchors.chronotropic_reserve_bpm is not None                                             # Enmienda 4
    assert anchors.arrival_bicarbonate == 17.3 and anchors.intrinsic_respiratory_rate == 16.0        # D2
    assert profile.acid_to_drive_gain is not None                                                   # D2
    assert profile.respiratory_mechanics is False and profile.respiratory_quotient is None           # D3
    assert profile.amendment_2 is not None                                                          # D4
    assert profile.vasoconstrictor_support_to_tone_gain == 0.6                                      # D4


def test_a3_un_caso_un_camino_o_un_resultado_ajeno_falla_cerrado():
    with pytest.raises(cc.NotPartOfThisCandidate):
        cc.anchors_for("acs_61m")
    with pytest.raises(cc.NotPartOfThisCandidate):
        cc.resolve("gi_bleed_57m", "Z")
    with pytest.raises(cc.NotPartOfThisCandidate):
        cc.after_source_control("gi_bleed_57m", "ALMOST")


# -- B. las veinte regeneradas y los caminos nuevos ---------------------------------------------------------------
def test_b1_son_veinte_trayectorias_y_ocho_posteriores_al_control():
    said = cc.findings()
    assert len(said["regenerated"]) == 20 == len(cc.CASES) * len(cc.PATHS)
    assert len(said["after_source_control"]) == 8 == len(cc.CASES) * len(stages.OUTCOME_NAMES)


def test_b2_un_paso_que_no_ocurre_se_declara_con_su_disparador():
    """Lo que el defecto de integridad de E4 enseñó: un camino condicional cuyo paso no se alcanza tiene que
    decirlo. Y sobre el candidato común cambia CUÁLES no se alcanzan, porque el paciente ahora sí se reanima."""
    said = cc.trajectory("gi_bleed_57m", "B")
    assert said["steps_that_did_not_happen"], "el paso del vasopresor de B no se alcanza sobre este candidato"
    assert said["steps_that_did_not_happen"][0]["trigger"] == ["hypotensive_from", 15]
    assert "never held" in said["steps_that_did_not_happen"][0]["why"]
    # Y el paso que sí ocurrió está, con su minuto.
    assert said["steps_that_happened"][0]["minute"] == 0


def test_b3_los_cuatro_resultados_del_procedimiento_tienen_su_camino():
    for name in stages.OUTCOME_NAMES:
        said = cc.after_source_control("gi_bleed_57m", name)
        assert said["source_control"][0] == name
        assert said["series"][-1]["minute"] == cc.HORIZON


# -- C. la coherencia simultánea de las diez variables -------------------------------------------------------------
def test_c1_las_veintiocho_trayectorias_son_coherentes_a_la_vez():
    said = cc.findings()["coherence"]
    assert said["checked"] == 28 and said["coherent"] == 28, said["violations"]
    assert said["violations"] == {}


def test_c2_los_invariantes_son_de_mecanismo_y_dos_nacieron_demasiado_estrictos():
    """La corrección honesta: el invariante del relleno capilar fallaba en los cuatro caminos que empiezan por
    vasopresor, y el de la hemoglobina en el del cristaloide lento. Los dos llevan ahora su excepción mecánica."""
    assert len(cc.INVARIANTS) == 10
    assert "vasoconstrictor" in cc.INVARIANTS["perfusion_and_refill_oppose"]
    assert "hemoconcentración" in cc.INVARIANTS["haemoglobin_rises_only_with_blood"]


def test_c3_la_frecuencia_respiratoria_se_desacopla_del_lactato():
    """El invariante que sólo existe después de D2, enunciado como lo que de verdad es.

    La correlación está rota, no invertida. Hay trayectorias en las que el lactato sube en cada intervalo medido y
    la FR baja en **todos** —las reanimadas, donde la carga ácida se aclara aunque el lactato siga subiendo— y hay
    trayectorias en las que la FR sube con él —las no reanimadas, donde la carga se produce más rápido de lo que se
    aclara—. Con la vía anterior la FR habría subido con el lactato en **las dos**, porque era su función.
    """
    rows = cc.findings()["respiratory_rate_against_the_lactate"]
    completo = [key for key, row in rows.items()
                if row["minutes_where_the_lactate_rose"] > 0
                and row["minutes_where_the_rate_fell_anyway"] == row["minutes_where_the_lactate_rose"]]
    ninguno = [key for key, row in rows.items()
               if row["minutes_where_the_lactate_rose"] > 0 and row["minutes_where_the_rate_fell_anyway"] == 0]
    assert len(completo) >= 8, completo
    assert len(ninguno) >= 2, ninguno
    assert set(completo) & set(ninguno) == set()


def test_c4_cada_trayectoria_trae_las_diez_variables_en_cada_minuto():
    said = cc.trajectory("gi_bleed_72f", "A")
    for row in said["series"]:
        for name in cc.VARIABLES:
            assert name in row and row[name] is not None


# -- D. lo que el candidato no es ------------------------------------------------------------------------------------
def test_d1_no_corre_por_la_autoridad_viva_y_lo_dice():
    said = cc.findings()
    assert said["through_the_live_authority"] is False and cc.THROUGH_THE_LIVE_AUTHORITY is False
    assert "no regeneration through the live authority" in said["not_claimed"]
    assert "declared limitation" in said["d7"]
