"""Las dieciséis trayectorias integrales regeneradas bajo la configuración conjunta, con los catorce invariantes.

Lo que protege:
  * que las dieciséis se regeneren bajo la configuración **completa** —llegada declarada, déficit de volumen,
    reserva cronotrópica individual, vía ácido-base, consciencia y lector del tono— y no bajo el perfil pelado;
  * que los once invariantes de la etapa 3B se corran **sin tocarlos**, y que los que no tuvieron nada que leer se
    **nombren** en vez de contarse como protección;
  * que el defecto de unidad del lector heredado quede clasificado **hallazgo por hallazgo, con la cuenta rehecha**,
    y que lo que la cuenta corregida no exonere siga siendo una violación;
  * que de las cinco variables que E4 encontró inertes sólo quede inerte la saturación, que es lo correcto;
  * que el cuadro de estados distinga lo **efectivamente** resuelto de lo resuelto **experimentalmente**.

Lo que no protege: las veinte pantallas de revisión **no se regeneran** y este ciclo no las toca; ninguna magnitud
provisional está aprobada; y `development_trajectory.py` **no se edita** —su digesto está fijado por el conjunto de
revisión de la etapa 3B—, de modo que el defecto de unidad se declara y se corrige en un invariante propio, no en él.
"""
from __future__ import annotations

from test_lineage_gate import lineage_gate  # noqa: F401  (el portón del linaje, evaluado en la corrida)

import pytest

import development_trajectory as dt
import test_gi_full_regeneration as fr


@pytest.fixture(scope="module")
def rows():
    return fr.coherences()


# -- A. la regeneración corre sobre la configuración completa ------------------------------------------------------
def test_a1_son_dieciseis_y_llevan_la_configuracion_conjunta():
    items = fr.trajectories()
    assert len(items) == len(fr.CASES) * len(fr.CLASSES) == 16
    for item in items:
        assert "declared arrival" in item["configuration"]
        assert "acid-base" in item["configuration"]
        assert len(item["minutes"]) == fr.HORIZON_MIN + 1


def test_a2_la_llegada_y_el_perfil_no_se_vuelven_a_declarar_aqui():
    """La configuración se toma de donde ya vive: declararla dos veces sería tener dos llegadas y dos perfiles."""
    import test_gi_consciousness_response as joint
    assert fr.run("gi_bleed_57m", "untreated").states[0].D == joint.anchors_for("gi_bleed_57m").arrival_oxygen_debt


def test_a3_las_veinte_pantallas_de_revision_no_se_regeneran():
    assert fr.REGENERATES_THE_TWENTY_REVIEW_SCREENS is False
    assert "not regenerated" in fr.findings()["not_claimed"]


def test_a4_un_caso_o_clase_fuera_de_la_regeneracion_falla_cerrado():
    with pytest.raises(fr.NotPartOfThisRegeneration):
        fr.trajectory("gi_bleed_57m", "something_else")
    with pytest.raises(fr.NotPartOfThisRegeneration):
        fr.trajectory("another_case", "untreated")


# -- B. los once heredados, sin tocarlos ----------------------------------------------------------------------------
def test_b1_los_once_heredados_se_corren_tal_como_estan(rows):
    assert len(dt.CHECKS) == 11
    for item in rows:
        assert [row["name"] for row in item["inherited"]["checks"]] == [check.name for check in dt.CHECKS]
        assert item["inherited"]["checks_that_could_not_run"] == []


def test_b2_los_que_no_leyeron_nada_se_nombran(rows):
    said = fr.inherited_checks_that_said_nothing(rows)
    assert "one_source_for_each_variable" in said["said_nothing_here"]
    assert "cross_engine_divergence" in said["said_nothing_here"]
    assert "no legacy observation" in said["why_the_engine_checks_are_silent"]


def test_b3_el_modulo_heredado_no_se_edita():
    """Su digesto está fijado por el conjunto de revisión de la etapa 3B: editarlo invalidaría esa procedencia."""
    import hashlib
    import pathlib
    import test_phase3_gi_stage3b as pinned
    digest = hashlib.sha256(pathlib.Path("development_trajectory.py").read_bytes()).hexdigest()
    assert digest == pinned.GENERATING_CODE_AT_GENERATION["development_trajectory.py"], (
        "development_trajectory.py cambió: su digesto está fijado por el conjunto de revisión de la etapa 3B")


# -- C. el defecto de unidad del lector -------------------------------------------------------------------------------
def test_c1_el_defecto_de_unidad_se_clasifica_hallazgo_por_hallazgo(rows):
    """No se excusa en bloque: cada hallazgo se rehace con el índice de entrega en su minuto exacto."""
    explained = [entry for item in rows for entry in item["reader_unit_defect"]["explained_by_the_unit"]]
    unexplained = [entry for item in rows for entry in item["reader_unit_defect"]["still_a_violation"]]
    assert explained, "el defecto de unidad debería aparecer en los cursos que reaniman"
    assert unexplained == [], unexplained
    for entry in explained:
        assert entry["the_index_is_below_demand"] is True
        assert entry["delivery_index"] < entry["demand_index"]


def test_c2_el_invariante_corregido_no_halla_nada(rows):
    """La relación causal, leída en la misma unidad, se cumple en las dieciséis."""
    found = [row for item in rows for row in item["added_here"]["findings"]
             if row["check"] == "debt_follows_the_delivery_index"]
    assert found == [], found


def test_c3_sin_el_defecto_de_unidad_las_dieciseis_son_coherentes(rows):
    assert sum(int(item["violations"]) for item in rows) == 0
    assert [item["path_id"] for item in rows if not item["coherent"]] == []
    # y el lector heredado, tal como cuenta él, sí las contaría como violaciones: la diferencia se dice
    assert sum(int(item["violations_as_the_inherited_reader_counts_them"]) for item in rows) > 0


def test_c4_el_defecto_es_previo_y_estaba_latente():
    """La llegada certificada de los dos casos declara la razón de entrega neutra: por eso nunca había aparecido."""
    from clinical_core import gi_reference
    for case_id in fr.CASES:
        assert float(gi_reference.canonical_anchors(case_id).arrival_delivery_ratio) == 1.0, case_id


# -- D. qué dejó de estar inerte ---------------------------------------------------------------------------------------
def test_d1_solo_la_saturacion_queda_inerte():
    said = fr.what_moved()
    assert said["only_the_saturation_is_inert"] is True, said["inert"]
    assert said["of"] == 16
    inert = {row["variable"]: row["trajectories"] for row in said["inert"]}
    assert inert == {"spo2": 16}


@pytest.mark.parametrize("case_id", fr.CASES)
@pytest.mark.parametrize("variable", ("hr", "respiratory_rate", "crt_s"))
def test_d2_el_tratado_baja_por_debajo_de_su_llegada_y_el_no_tratado_no(case_id, variable):
    said = fr.separation(case_id, variable)
    assert said["treated_falls_below_arrival"] is True, said
    assert said["separation"] > 0.0, said


@pytest.mark.parametrize("case_id", fr.CASES)
def test_d3_el_lactato_se_separa_pero_no_baja_de_su_llegada(case_id):
    """El hallazgo medido de este ciclo, fijado como está: el lactato distingue los cursos y aun así no baja."""
    said = fr.separation(case_id, "lactate")
    assert said["separation"] > 0.0
    assert said["treated_falls_below_arrival"] is False


@pytest.mark.parametrize("case_id", fr.CASES)
def test_d4_la_saturacion_no_se_separa_en_absoluto(case_id):
    said = fr.separation(case_id, "spo2")
    assert said["separation"] == 0.0
    assert said["treated_at_the_horizon"] == said["arrival"]


# -- E. los tres invariantes propios ------------------------------------------------------------------------------------
def test_e1_la_saturacion_no_se_escribe_en_ninguna_trayectoria(rows):
    found = [row for item in rows for row in item["added_here"]["findings"]
             if row["check"] == "the_saturation_is_never_written"]
    assert found == [], found


def test_e2_ningun_resangrado_sin_declarar(rows):
    found = [row for item in rows for row in item["added_here"]["findings"]
             if row["check"] == "rebleeding_is_declared"]
    assert found == [], found


def test_e3_los_dos_canales_del_agotamiento_se_reportan_como_limitacion_medida(rows):
    found = [row for item in rows for row in item["added_here"]["findings"]
             if row["check"] == "the_two_exhaustion_channels"]
    assert found, "la contradicción medida debería reportarse, no desaparecer"
    for row in found:
        assert row["kind"] == dt.LIMITATION
        assert "opposite directions" in row["detail"]


def test_e4_el_invariante_del_resangrado_caza_uno_sin_declarar():
    """Control positivo: el invariante tiene que fallar cuando la fracción sube sin que nada la declare."""
    item = {"minutes": [
        {"minute": 0, "state": {"disease": {"gi": {"bleeding_fraction": 1.0, "controlled_at": None}}}},
        {"minute": 1, "state": {"disease": {"gi": {"bleeding_fraction": 0.1, "controlled_at": 1}}}},
        {"minute": 2, "state": {"disease": {"gi": {"bleeding_fraction": 1.0, "controlled_at": 1}}}}]}
    found = fr.check_rebleeding_is_declared(item)
    assert len(found) == 1 and found[0].kind == dt.VIOLATION, found
    item["minutes"][2]["state"]["disease"]["gi"]["rebleeding_from_minute"] = 2
    assert fr.check_rebleeding_is_declared(item) == []


def test_e5_el_invariante_de_la_saturacion_caza_una_doblada():
    item = {"minutes": [{"minute": 0, "observables": {"spo2": 97.0}},
                        {"minute": 1, "observables": {"spo2": 95.6}}]}
    found = fr.check_the_saturation_is_never_written(item)
    assert len(found) == 1 and found[0].kind == dt.VIOLATION, found


# -- F. el cuadro de estados -------------------------------------------------------------------------------------------
def test_f1_el_cuadro_distingue_lo_efectivo_de_lo_experimental():
    said = fr.STATUS
    assert said["C-D3 saturation"]["status"] == fr.EFFECTIVE
    assert said["C-D7 loss independent of pressure"]["status"] == fr.OPEN
    for name, row in said.items():
        assert row["status"] in (fr.EFFECTIVE, fr.EXPERIMENTAL, fr.OPEN), name
        assert row["what_is_done"] and row["what_is_missing"], name


def test_f2_solo_lo_que_no_depende_de_una_magnitud_provisional_es_efectivo():
    effective = [name for name, row in fr.STATUS.items() if row["status"] == fr.EFFECTIVE]
    assert effective == ["C-D3 saturation"], effective
