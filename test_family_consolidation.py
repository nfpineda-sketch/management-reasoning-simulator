"""Las nueve dimensiones y los seis casos. Punto 5 del mandato nocturno del 2026-12-29."""

from __future__ import annotations

import pytest

import test_family_consolidation_analysis as r


def test_a1_la_medicion_no_tiene_defectos():
    assert r.consolidation_problems() == []


def test_b1_los_casos_que_no_ejecutan_tienen_TRES_causas_distintas_y_solo_una_es_un_adaptador():
    """*[2026-12-31, `TD-1702`]* Aquí iba la tupla de **cuatro nombres** del grupo sin adaptador y un `== 6` final.
    Los dos envejecieron juntos al registrarse el adaptador del trauma (`92cce6c8`): `trauma_hemothorax_41m` y
    `trauma_limb_hemorrhage_27m` salieron del grupo porque **ahora ejecutan**, y los casos que no ejecutan pasaron de
    seis a cuatro. No era un defecto, y reescribir la tupla con dos nombres la dejaría envejecer con la decimotercera
    familia. Lo que se pone en su lugar se **deriva** del banco y del registro, así que acompaña solo a cada familia
    nueva, y añade dos comprobaciones que la tupla no hacía: que los que salieron del techo **ejecutan de verdad**, y
    que el techo sólo puede bajar.
    """
    import clinical_cases as cc
    import runtime_shadow_families as rsf
    grouped = r.causes()
    sin_adaptador = {item["id"] for familia, data in cc.FAMILIES.items() for item in data["variants"]
                     if familia not in rsf.REGISTERED_ADAPTERS}
    assert set(grouped[r.NO_ADAPTER]) == sin_adaptador, "el grupo sin adaptador ya no es el que el registro dice"
    assert grouped[r.OUTSIDE_THE_ADAPTER] == ("pulmonary_edema_75f",)
    assert grouped[r.REFUSED_BY_THE_ARRIVAL_RULE] == ("anaphylaxis_63m_betablocked",)
    assert len(grouped) == 3, "las tres causas distintas siguen estando las tres"
    # El techo sólo baja: un nombre fuera de él sería un caso que ejecutaba y dejó de ejecutar.
    assert set(r.cases_that_do_not_execute()) <= set(r.NOT_EXECUTING_CEILING)
    assert sum(len(v) for v in grouped.values()) == len(r.cases_that_do_not_execute()) <= len(r.NOT_EXECUTING_CEILING)
    # Y el complemento cierra contra el banco entero, sin recontar nada a mano.
    assert len(r.cases_that_execute()) + len(r.cases_that_do_not_execute()) == len(r._bank_case_ids()) == 31


def test_b1b_los_que_salieron_del_techo_ejecutan_de_verdad_y_no_estan_certificados():
    """Las dos mitades de la distinción, medidas por separado y nunca sumadas.

    Que el trauma ejecute en **sombra** no lo certifica: sus dos casos corren por un adaptador REGISTRADO, con
    `live = False`, y los adaptadores certificados —los que están dentro del digesto del núcleo— siguen siendo seis.
    """
    salieron = r.cases_that_began_to_execute()
    assert salieron == ("trauma_hemothorax_41m", "trauma_limb_hemorrhage_27m")
    assert set(salieron) <= set(r.cases_that_execute()), "salieron del techo sin ejecutar"
    assert not set(salieron) & set(r.cases_that_do_not_execute())
    cifras = r.registration_is_not_certification()
    assert cifras["certified_adapters"] == 6 < cifras["registered_adapters"] == 11
    assert "trauma" in cifras["registered_but_not_certified"]
    assert cifras["none_of_the_registered_is_live"] is True
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False


def test_b1c_control_positivo_las_tres_guardas_nuevas_muerden(monkeypatch):
    """Sustituir un `== 6` por un techo sólo vale si el techo **muerde**, así que se mide en vez de afirmarse.

    Las tres se ejercen sobre la medición real, cambiando sólo su resultado: un caso que ejecutaba y deja de
    ejecutar, un caso del banco que no aparece en ninguna de las dos listas, y una causa que no es ninguna de las
    tres. Ninguna de las tres la veía el conteo que había: `== 6` se cumple igual con los seis nombres cambiados.
    """
    base = r._classified()

    def suplantar(not_executing, executing):
        monkeypatch.setattr(r, "_classified", lambda: {"not_executing": not_executing, "executing": executing})

    assert r.consolidation_problems() == []

    suplantar(dict(base["not_executing"], gi_bleed_57m={"family": "gi_bleed", "cause": r.NO_ADAPTER, "detail": "x"}),
              tuple(c for c in base["executing"] if c != "gi_bleed_57m"))
    assert r.consolidation_problems() == ["un caso que ejecutaba dejó de ejecutar: ['gi_bleed_57m']"]

    suplantar(base["not_executing"], base["executing"][1:])
    assert r.consolidation_problems() == ["hay casos del banco que no están ni entre los que ejecutan ni entre los "
                                          "que no"]

    suplantar(dict(base["not_executing"], renal_colic_34m={"family": "renal_colic", "cause": "OTRA", "detail": "x"}),
              base["executing"])
    assert "renal_colic_34m tiene una causa que no es ninguna de las tres: OTRA" in r.consolidation_problems()


def test_b2_el_caso_de_anafilaxia_lo_rechaza_la_regla_de_llegada_y_eso_es_correcto():
    """Betabloqueado y en fibrilación auricular: anclarlo exige la arquitectura de ritmo, no un adaptador."""
    row = r.the_six()["anaphylaxis_63m_betablocked"]
    assert row["cause"] == r.REFUSED_BY_THE_ARRIVAL_RULE
    assert "only a sinus arrival is anchored" in row["detail"]
    assert "AF" in row["detail"]
    nots = r.what_this_does_not_do()
    assert any("exige la Enmienda 8" in text for text in nots)


def test_c1_las_nueve_dimensiones_estan_y_cuatro_se_declaran_NO_medidas():
    checked = r.what_is_missing_per_dimension()
    assert len(r.DIMENSIONS) == 9
    measured = tuple(n for n in r.DIMENSIONS if checked[n]["measured"])
    unmeasured = tuple(n for n in r.DIMENSIONS if not checked[n]["measured"])
    assert len(measured) == 5 and len(unmeasured) == 4
    assert unmeasured == ("interactions_between_treatments", "complications", "recovery", "relapse")
    for name in unmeasured:
        assert checked[name]["why"], f"{name} debe decir por qué no se midió"


def test_c2_las_cuatro_no_medidas_lo_estan_por_una_razon_estructural_no_por_pereza():
    checked = r.what_is_missing_per_dimension()
    assert "no hay dos intervenciones que interactuar" in checked["interactions_between_treatments"]["why"]
    assert "ninguna familia declara una complicación" in checked["complications"]["why"]
    assert "sólo GI tiene el control de la fuente" in checked["recovery"]["why"]
    assert "sin recuperación no hay recaída" in checked["relapse"]["why"]


def test_d1_ninguna_familia_se_queda_completamente_quieta_en_sesenta_minutos():
    checked = r.what_is_missing_per_dimension()
    assert checked["deterioration_without_treatment"]["families_that_do_not_move_at_all"] == ()
    assert checked["deterioration_without_treatment"]["families_that_deteriorate"] >= 6


def test_d2_la_respuesta_al_oxigeno_es_graduada_en_seis_familias():
    """Parcial (FiO2 0,28) < completa (0,60): la dosis importa."""
    checked = r.what_is_missing_per_dimension()
    graded = checked["partial_and_full_response"]["families_with_a_graded_response"]
    assert graded == ("acs", "asthma", "gi_bleed", "opioid", "pulmonary_edema", "pulmonary_embolism")
    rows = r.dimensions_measured()
    spo2 = rows["asthma"]["partial_and_full_response"]["spo2"]
    assert spo2["none"] < spo2["partial_28"] < spo2["full_60"]


def test_e1_solo_tres_observables_llegan_a_la_aplicacion():
    checked = r.what_is_missing_per_dimension()
    assert "tres" in checked["observables_reaching_the_app"]["detail"]
    assert "sólo en los dos casos de GI" in checked["observables_reaching_the_app"]["detail"]


def test_e2_no_se_sumo_ningun_adaptador():
    """«No te limites a sumar adaptadores.»"""
    nots = r.what_this_does_not_do()
    assert any("sumarlos era justo lo que el punto 5 dice que no basta" in text for text in nots)
    assert any("no mapea ninguna intervención nueva" in text for text in nots)
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
