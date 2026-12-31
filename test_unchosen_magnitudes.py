"""Fija el inventario de lo que nadie ha elegido. Puntos 2 y 8 del mandato nocturno del 2026-12-29."""

from __future__ import annotations

import dataclasses

from clinical_core.derived import CoreProfile

import test_unchosen_magnitudes_analysis as u

#: EL INVENTARIO DECLARADO, por clase y por nombre. Es el **único** sitio del arnés que una etapa nueva del núcleo
#: mueve, y moverlo es el acto que este archivo existe para pedir: clasificar el campo que la etapa dejó apagado.
#:
#: *[`TD-1300`, 2026-12-31: antes las tres clases se fijaban por CIFRA (12 / 4 / 2) en `test_b1` y otra vez en
#: `test_d1`, el censo de apagados por cifra (18) en `test_a1`, el de GI (25) en `test_a2` y el total de campos del
#: perfil (78) en `test_a1`. Las cinco cifras son **derivadas** de dos cosas —la tabla de clases de la capa de
#: análisis y el propio perfil—, así que un campo nuevo las mueve todas a la vez sin que nada de lo que el arnés
#: protege haya cambiado: la OCTAVA enmienda añadió `lactate_clearance_adequacy_rule`, UNSET, y puso rojas tres de
#: las ocho pruebas. Escribirlas por NOMBRE en un solo sitio es **más estrecho**, no más flojo: una cifra no dice
#: cuál campo entró ni en qué clase, y un nombre sí. Lo que sigue intacto, y es lo que importa, es que **nada quede
#: sin clasificar** (`UNCLASSIFIED == ()`), que el censo no **encoja** y que el perfil viaje entero.]*
INVENTARIO = {
    "MAGNITUDE": ("cerebral_glucose_gain", "collapse_burden_limit", "collapse_output_threshold",
                  "collapse_repayment_tau_min", "distress_to_respiratory_drive_gain",
                  "distress_to_sympathetic_gain", "hypoventilation_oxygenation_transmission_fraction",
                  "hypoxaemic_to_drive_gain", "respiratory_quotient", "systemic_stress_to_sympathetic_gain",
                  "vasoconstrictor_support_to_tone_gain", "vasodilatory_burden_to_tone_gain"),
    "RULE": ("amendment_2", "arrival_impairment_provenance_rule", "conduction_block_rule",
             "lactate_clearance_adequacy_rule", "reversible_load_rule"),
    "MAPPING": ("cerebral_glucose_mapping", "hypoxaemic_drive_mapping"),
    "UNCLASSIFIED": (),
}
#: Los pisos medidos el 2026-12-31 sobre la OCTAVA enmienda. Son pisos y no igualdades porque el censo sólo crece con
#: cada etapa abierta; **bajar** sí sería un defecto —querría decir que una familia empezó a declarar algo sin que
#: nadie lo decidiera, o que un campo desapareció del perfil— y por eso se afirma en esa dirección.
PISO_APAGADOS_EN_TODAS = 19
PISO_APAGADOS_DE_GI = 26
PISO_CAMPOS_DEL_PERFIL = 79


def test_a1_los_campos_apagados_en_las_seis_familias_son_el_inventario_declarado():
    everywhere = u.unset_in_every_family()
    assert set(everywhere) == {name for names in INVENTARIO.values() for name in names}, sorted(everywhere)
    assert len(everywhere) >= PISO_APAGADOS_EN_TODAS, everywhere
    per = u.unset_per_family()
    assert set(per) == {"acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism"}
    # El perfil viaja ENTERO: ni un campo menos que el que el núcleo declara, y nunca menos que el piso medido.
    campos = len(dataclasses.fields(CoreProfile))
    assert campos >= PISO_CAMPOS_DEL_PERFIL, campos
    for family, row in per.items():
        assert row["total_fields"] == campos, family
        assert set(everywhere) <= set(row["unset"]), family


def test_a2_gi_es_la_que_mas_deja_apagado():
    per = u.unset_per_family()
    mayor = max(r["how_many_unset"] for r in per.values())
    assert per["gi_bleed"]["how_many_unset"] == mayor
    assert mayor >= PISO_APAGADOS_DE_GI
    # y es la ÚNICA que llega a ese máximo: «la que más deja apagado» sería falso compartido con otra familia.
    assert [f for f, r in per.items() if r["how_many_unset"] == mayor] == ["gi_bleed"]


def test_b1_las_tres_clases_no_son_lo_mismo_y_ninguna_queda_sin_clasificar():
    classes = u.by_class()
    assert classes["UNCLASSIFIED"] == (), ("un campo apagado en las seis familias sin clasificar: clasifícalo en "
                                          "`test_unchosen_magnitudes_analysis.CLASSES` leyendo lo que su etapa "
                                          "declara de él, y nómbralo en `INVENTARIO`", classes["UNCLASSIFIED"])
    for clase, esperados in INVENTARIO.items():
        assert classes[clase] == tuple(sorted(esperados)), clase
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
    for stage in ("amendment_2", "amendment_5", "amendment_6", "amendment_7", "amendment_8"):
        assert stages[stage]["active_implementations"] == 0, stage
        assert stages[stage]["families_that_declare_any"] == (), stage
        assert stages[stage]["unset_in_every_family"] == tuple(sorted(stages[stage]["fields"])), stage


def test_d1_la_condicion_que_falta_no_es_un_adaptador():
    blocker = u.what_blocks_the_legacy_retirement()
    # *[`TD-1300`]* Las tres cifras se leen del inventario declarado, que es donde se escriben por nombre: antes
    # estaban aquí otra vez como literales y una etapa nueva las movía en dos sitios a la vez.
    assert blocker["magnitudes_nobody_chose"] == len(INVENTARIO["MAGNITUDE"]) == 12
    assert blocker["rules_nobody_decided"] == len(INVENTARIO["RULE"])
    assert blocker["mappings_nobody_designed"] == len(INVENTARIO["MAPPING"]) == 2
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
