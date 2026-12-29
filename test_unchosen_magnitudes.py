"""Fija el inventario de lo que nadie ha elegido. Puntos 2 y 8 del mandato nocturno del 2026-12-29."""

from __future__ import annotations

import test_unchosen_magnitudes_analysis as u


def test_a1_dieciocho_campos_estan_apagados_en_las_seis_familias():
    everywhere = u.unset_in_every_family()
    assert len(everywhere) == 18, everywhere
    per = u.unset_per_family()
    assert set(per) == {"acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"}
    for family, row in per.items():
        assert row["total_fields"] == 78, family
        assert set(everywhere) <= set(row["unset"]), family


def test_a2_gi_es_la_que_mas_deja_apagado():
    per = u.unset_per_family()
    assert per["gi_bleed"]["how_many_unset"] == 25
    assert max(r["how_many_unset"] for r in per.values()) == 25


def test_b1_las_tres_clases_no_son_lo_mismo_y_ninguna_queda_sin_clasificar():
    classes = u.by_class()
    assert len(classes["MAGNITUDE"]) == 12
    assert len(classes["RULE"]) == 4
    assert len(classes["MAPPING"]) == 2
    assert classes["UNCLASSIFIED"] == ()
    assert sum(len(v) for v in classes.values()) == len(u.unset_in_every_family())


def test_b2_una_magnitud_pide_fundamento_una_regla_una_decision_y_un_mapeo_diseno():
    classes = u.by_class()
    assert "distress_to_sympathetic_gain" in classes["MAGNITUDE"]
    assert "conduction_block_rule" in classes["RULE"]
    assert "arrival_impairment_provenance_rule" in classes["RULE"]
    assert "cerebral_glucose_mapping" in classes["MAPPING"]


def test_c1_las_enmiendas_abiertas_tienen_cero_implementaciones_activas():
    """El punto 8 pide no mantener dos implementaciones activas del mismo mecanismo. Aquí pasa lo contrario: hay
    mecanismos abiertos y probados que **ninguna familia declara**."""
    stages = u.the_amendments_nobody_uses()
    for stage in ("amendment_2", "amendment_5", "amendment_6", "amendment_7"):
        assert stages[stage]["active_implementations"] == 0, stage
        assert stages[stage]["families_that_declare_any"] == (), stage
        assert stages[stage]["unset_in_every_family"] == tuple(sorted(stages[stage]["fields"])), stage


def test_d1_la_condicion_que_falta_no_es_un_adaptador():
    blocker = u.what_blocks_the_legacy_retirement()
    assert blocker["magnitudes_nobody_chose"] == 12
    assert blocker["rules_nobody_decided"] == 4
    assert blocker["mappings_nobody_designed"] == 2
    assert "no faltan adaptadores ni mecanismos" in blocker["what_is_NOT_the_blocker"]
    assert "trabajo clínico y docente" in blocker["the_condition"]


def test_d2_cada_campo_ya_nombrado_cita_su_deuda_y_no_se_inventa_ninguna():
    """Las deudas citadas son sólo las que esta jornada registró de verdad."""
    for name, text in u.ALREADY_NAMED.items():
        assert name in u.CLASSES, name
        assert any(tag in text for tag in ("TD-", "Enmienda")), (name, text)


def test_e1_no_elige_nada_y_apagado_no_es_defecto():
    assert any("no elige ninguna magnitud" in t for t in u.what_this_does_not_do())
    assert any("apagado por omisión es una decisión declarada" in t for t in u.what_this_does_not_do())
