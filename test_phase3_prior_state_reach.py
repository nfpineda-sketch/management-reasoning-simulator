"""Enmienda 5 · decisión 8: lo que la auditoría del estado previo y las etapas de enfermedad miden, con sus cifras.

Lo que protege: que la lista de quién lee cada campo previo sea una MEDICIÓN y no una tabla envejecida; que los
campos que ningún mecanismo lee estén nombrados; que la no identificabilidad del par reserva x entrega de llegada
esté medida y no supuesta; que la regla de no doble contabilidad falle cerrado; y que una etapa no vuelva a meter
como carga acumulada un déficit que ya vive en otra coordenada.

Lo que NO protege: ninguna etapa está elegida, ninguna magnitud calibrada, nada de esto escribe un estado vivo ni
toca `clinical_core/`.

CÓMO SE CORRE DE VERDAD. La Enmienda 5 está ABIERTA y la compuerta de linaje rechaza el núcleo activo (CANDIDATE), que
es su estado declarado y no un defecto. Estas pruebas se SALTAN sin la vista previa y se EJECUTAN con ella:

    MRS_CORE_CERTIFICATION_PREVIEW=PHASE2_AMENDMENT_5 python3 -m pytest -q -p no:cacheprovider \\
        -p test_core_certification_preview test_phase3_prior_state_reach.py

El salto va en una fixture y NO en `pytestmark`: la vista previa es una fixture de sesión, de modo que un
`skipif` evaluado al importar el módulo se decide ANTES de que la vista previa exista y salta igual con ella puesta.
Una prueba de este archivo lo comprueba, para que no vuelva a pasar en silencio.
"""
from __future__ import annotations

import pytest

import runtime_shadow_evidence as _lineage

import test_core_disease_stage as stage
import test_core_prior_state_reach as audit


import runtime_shadow as rs

from test_lineage_gate import lineage_gate  # noqa: F401  (PHASE2_AMENDMENT_5: el porton del linaje, evaluado en la corrida)


@pytest.fixture(scope="module")
def table():
    return audit.families()


# -- A. qué es, y qué no se hizo ---------------------------------------------------------------------------------------
def test_a1_la_auditoria_declara_sus_seis_campos_y_no_declara_ningun_paciente():
    said = audit.statement()
    assert set(said["fields"]) == set(audit.PRIOR_STATE_FIELDS) and len(said["fields"]) == 6
    assert said["declares_any_patient"] is False and said["edits_the_core"] is False
    assert said["clinically_approved"] is False
    # Los seis déficits del mapa, cada uno con su coordenada y su prohibición escrita.
    assert len(said["deficits"]) == 6
    for name, row in said["deficits"].items():
        assert row["coordinate"] and row["do_not_also"], name


def test_a2_la_vista_previa_no_levanta_un_skipif_evaluado_al_importar():
    """El salto tiene que estar en una fixture: un `pytestmark` se decide antes de que la vista previa exista.

    No es una observación de estilo. `test_phase3_cerebral_oxygen.py` y los otros ocho módulos de la Fase 3 ponen
    `pytest.mark.skipif(not core_lineage_ok(), ...)` a nivel de módulo, y ese `not core_lineage_ok()` se evalúa al
    IMPORTAR, mientras la vista previa parchea `successor_status` en una fixture de SESIÓN que corre después. El
    resultado es que esos módulos se saltan también con la vista previa puesta, que es justo lo contrario de lo que
    la vista previa existe para hacer. Esta prueba, que sólo corre CON la vista previa, deja constancia de que aquí
    el salto es tardío y por tanto la medición es real.
    """
    assert _lineage.core_lineage_ok() is True
    verdict = _lineage.core_lineage_verdict()
    # `TD-1050` (2026-12-31): antes `== "PHASE2_AMENDMENT_5"`. Pin al miembro más nuevo del linaje (`TD-1000`): lo
    # rompieron la Enmienda 6, la 7 y la 8, ninguna abierta por esta línea, sin que lo que la prueba protege --que el
    # salto sea TARDÍO, y por tanto que la vista previa de verdad levante la medición-- cambiara. Lo que no envejece:
    # que el veredicto nombre el miembro ACTIVO del linaje y que ese miembro esté **en** el linaje. Que el salto sea
    # tardío lo sigue probando el `core_lineage_ok() is True` de arriba, que sólo es cierto bajo la vista previa.
    assert verdict["active_core"] == rs.CORE_LINEAGE[-1].version_id
    assert verdict["active_core"] in {version.version_id for version in rs.CORE_LINEAGE}
    assert verdict["historical_closure_verifies"] is True and verdict["active_core_in_lineage"] is True


# -- B. la mitad estática: quién NOMBRA cada campo -----------------------------------------------------------------------
def test_b1_los_lectores_directos_se_leen_del_nucleo_y_son_estos():
    """La lista sale del AST de `clinical_core/` en el momento de la prueba, no de una tabla escrita a mano."""
    assert audit.mechanisms_that_name("arrival_delivery_ratio") == (
        "derived.py:effective_delivery", "systemic_consciousness.py:relative_delivery")
    assert audit.mechanisms_that_name("arrival_oxygen_debt") == (
        "derived.py:arrival_debt_drive", "derived.py:arrival_state")
    assert audit.mechanisms_that_name("arrival_lactate_excess") == (
        "derived.py:arrival_state", "derived.py:lactate_baseline")
    assert audit.mechanisms_that_name("preload_fraction") == ("derived.py:arrival_preload",)
    # `reference_preload_fraction` lo nombra UNA sola función, y es una lectura diagnóstica.
    assert audit.mechanisms_that_name("reference_preload_fraction") == ("derived.py:arrival_volume_deficit",)
    # La demanda basal es la más leída de las seis: seis funciones, y una de ellas el integrador de la deuda.
    demand = audit.mechanisms_that_name("metabolic_demand_baseline")
    assert len(demand) == 6 and "integration.py:_oxygen_debt" in demand and "derived.py:oxygen_demand" in demand


def test_b2_un_campo_que_no_es_del_estado_previo_falla_cerrado():
    with pytest.raises(audit.NotPartOfThisAudit):
        audit.direct_readers("hb")
    with pytest.raises(audit.NotPartOfThisAudit):
        audit.reach("gi_bleed_57m", "spo2")
    with pytest.raises(audit.NotPartOfThisAudit):
        audit.reach("sepsis", "arrival_delivery_ratio")


# -- C. la mitad dinámica: qué se MUEVE, familia por familia ---------------------------------------------------------
def test_c1_la_referencia_euvolemica_no_mueve_nada_en_ninguna_de_las_ocho_familias(table):
    """Está declarada en el núcleo, la nombra una función y NINGÚN mecanismo la lee. Medido, no supuesto."""
    assert audit.ignored_by_every_family("reference_preload_fraction", table=table) is True
    assert audit.MEASURED_AS_IGNORED == ("reference_preload_fraction",)


def test_c2_la_deuda_de_llegada_si_la_leen_tres_mecanismos_en_las_ocho_familias(table):
    """Es el punto que la decisión 8 pide comprobar ANTES de volver a sumarla: la deuda previa ya llega a sitios."""
    for family in sorted(table):
        row = audit.reach(family, "arrival_oxygen_debt", table=table)
        assert row["reaches_anything"] is True, family
        moves = row["moves"]
        # Es la condición inicial de D...
        assert moves["_debt_D"] == pytest.approx(40.0, abs=1e-6), family
        # ...mueve el impulso simpático y por él la frecuencia...
        assert moves["_sympathetic_drive"] > 0.0 and moves["pulse_rate_bpm"] > 0.0, family
        # ...y el lactato, porque D produce lactato.
        assert moves["lactate"] > 0.0, family
        # Y NO mueve la presión ni la entrega: la deuda no es un déficit de oferta.
        assert "map" not in moves and "delivery_rel" not in moves, family


def test_c3_el_exceso_de_lactato_de_llegada_solo_mueve_el_lactato(table):
    """No es daño acumulado: es la descomposición del lactato que el caso ya escribió. Subirlo no enferma a nadie."""
    for family in sorted(table):
        row = audit.reach(family, "arrival_lactate_excess", table=table)
        assert set(row["moves"]) == {"_lactate_excess", "lactate"}, (family, row["moves"])


def test_c4_el_llenado_de_llegada_solo_llega_donde_el_volumen_se_mueve(table):
    """`preload_fraction` entra por la CURVATURA: en el arribo no cambia nada, porque el arribo es la normalización.

    Por eso es material en los dos casos de hemorragia, que pierden volumen, y no mueve nada en la embolia, que
    declara el mismo campo y no mueve V.
    """
    for case in ("gi_bleed_57m", "gi_bleed_72f"):
        moves = audit.reach(case, "preload_fraction", table=table)["moves"]
        assert {"map", "sbp", "output_rel", "delivery_rel", "crt_s"} <= set(moves), case
        assert moves["map"] > 5.0, case
    assert audit.reach("pulmonary_embolism", "preload_fraction", table=table)["reaches_anything"] is False
    for family in ("acs", "asthma", "pulmonary_edema", "opioid_35m", "opioid_67f"):
        assert audit.reach(family, "preload_fraction", table=table)["probe"] == "NOT_APPLICABLE_TO_THIS_CASE", family


def test_c5_la_entrega_de_llegada_y_la_demanda_basal_quedan_absorbidas_donde_la_reserva_tiene_margen(table):
    """Un resultado que no se esperaba y que hay que decir: con reserva 2,5 una caída del 10 % de la entrega de
    llegada es INVISIBLE en cuatro familias, porque la extracción la absorbe entera.

    Es la interacción oferta - extracción - compensación que el mandato pide evaluar, medida: donde el producto
    reserva x entrega sigue por encima de la demanda, bajar la oferta no produce ningún déficit y no mueve nada.
    """
    absorbed = {family for family in table
                if not audit.reach(family, "arrival_delivery_ratio", table=table)["reaches_anything"]}
    assert absorbed == {"asthma", "pulmonary_edema", "opioid_35m", "opioid_67f"}
    for family in absorbed:
        # Y en las mismas cuatro, subir la demanda basal un 20 % mueve el índice de demanda y NADA más.
        assert set(audit.reach(family, "metabolic_demand_baseline", table=table)["moves"]) == {"_oxygen_demand"}, family
    # En las otras cuatro, las dos llegan a la deuda.
    for family in ("acs", "gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism"):
        assert audit.reach(family, "arrival_delivery_ratio", table=table)["moves"]["_debt_D"] > 0.0, family
        assert audit.reach(family, "metabolic_demand_baseline", table=table)["moves"]["_debt_D"] > 0.0, family


# -- D. la no identificabilidad del par, medida -------------------------------------------------------------------------
def test_d1_solo_el_producto_reserva_por_entrega_de_llegada_alcanza_la_deuda(table):
    """La medición que sostiene toda la regla de no doble contabilidad: 0,0 EXACTO en las ocho familias."""
    for family in sorted(table):
        row = audit.product_invariance(family, table=table)
        assert row["debt_is_identical"] is True, family
        assert row["worst_debt_difference"] == 0.0, (family, row["worst_debt_difference"])
        assert row["reserve_compensated"] == row["reserve"] * 2.0
        assert row["arrival_delivery_ratio_compensated"] == pytest.approx(row["arrival_delivery_ratio"] / 2.0)
    # Y una compensación que sacaría al núcleo de su dominio falla cerrado en vez de inventar un paciente.
    with pytest.raises(audit.NotPartOfThisAudit):
        audit.product_invariance("asthma", scale=0.5, table=table)


def test_d2_el_producto_es_neutro_PARA_LA_DEUDA_y_para_nada_mas(table):
    """EL HALLAZGO MATERIAL: el re-anclaje que divide la entrega de llegada por la reserva vuelve IMPOSIBLE la
    extracción que ese mismo índice implica.

    Con el perfil ácido-base con el que las ocho familias corren de verdad —reserva 2,5 y entrega de llegada 0,34—,
    el arribo de cuatro familias pide 2,941 veces la extracción normal, o sea 73,5 puntos de saturación, y al minuto
    60 `gi_bleed_57m` pide 109,3 puntos: por encima del techo aritmético de 100. La deuda es idéntica; la extracción
    no existe.
    """
    arrival = {family: audit.required_extraction(family, minutes=(0,), table=table)["minutes"][0]
               for family in sorted(table)}
    hard = {"acs", "gi_bleed_57m", "gi_bleed_72f", "pulmonary_embolism"}
    for family in hard:
        assert arrival[family]["required_extraction_over_normal"] == pytest.approx(2.941176, abs=1e-5), family
        assert arrival[family]["required_extraction_points"] == pytest.approx(73.5294, abs=1e-3), family
        # Posible por aritmética —la saturación venosa implícita queda apenas por encima de 22 %— e inverosímil por
        # clínica en dos de los tres testigos: no en el de 20 puntos, sí en el de 30 y en el de 40.
        assert arrival[family]["physiologically_possible"] is True, family
        arterial = arrival[family]["arterial_saturation"]
        assert arrival[family]["implied_venous_saturation"] == pytest.approx(arterial - 73.5294, abs=1e-3), family
        implausible = arrival[family]["clinically_implausible_by_witness"]
        assert implausible["CENTER_REFERENCE"] is True and implausible["HIGH"] is True, family
        assert implausible["LOW"] is bool(arrival[family]["implied_venous_saturation"] < 20.0), family
    for family in set(table) - hard:
        assert arrival[family]["required_extraction_points"] == pytest.approx(25.0, abs=1e-6), family
        assert not any(arrival[family]["clinically_implausible_by_witness"].values()), family
    # Y al minuto 60, dos familias salen del dominio aritmético: la extracción pedida pasa de la saturación arterial.
    late = {family: audit.required_extraction(family, minutes=(60,), table=table) for family in sorted(table)}
    impossible = {family for family, row in late.items() if not row["every_minute_is_possible"]}
    assert impossible == {"gi_bleed_57m", "pulmonary_embolism"}
    assert late["gi_bleed_57m"]["minutes"][60]["required_extraction_points"] == pytest.approx(109.3196, abs=1e-3)
    assert late["gi_bleed_57m"]["minutes"][60]["implied_venous_saturation"] < 0.0
    # Ningún testigo de saturación venosa viable está elegido: dónde está el límite es una decisión clínica.
    assert audit.CHOSEN_VIABLE_VENOUS_WITNESS is None


def test_d3_la_regla_de_no_doble_contabilidad_falla_cerrado():
    # Un déficit que el mapa no conoce.
    with pytest.raises(audit.NotPartOfThisAudit):
        audit.no_double_counting({"tissue_damage": "arrival_oxygen_debt"})
    # Dos déficits sobre la MISMA coordenada: eso es contarlo dos veces.
    with pytest.raises(audit.NotPartOfThisAudit):
        audit.no_double_counting({"accumulated_consequence": "arrival_oxygen_debt",
                                  "lactate_already_present": "arrival_oxygen_debt"})
    # Y uno bien declarado pasa, con su prohibición al lado.
    checked = audit.no_double_counting({"accumulated_consequence": "arrival_oxygen_debt",
                                        "lactate_already_present": "arrival_lactate_excess"})
    assert checked["one_coordinate_each"] is True and len(checked["prohibitions"]) == 2


# -- E. las etapas: pacientes en distintos momentos de su enfermedad ---------------------------------------------------
def test_e1_las_cuatro_etapas_pasan_la_regla_y_ninguna_esta_elegida():
    said = stage.statement()
    assert said["chosen"] is None and said["clinically_approved"] is False
    assert said["edits_the_core"] is False and said["writes_any_live_state"] is False
    assert len(said["stages"]) == 4
    for stage_id in stage.STAGES:
        checked = stage.check(stage_id)
        assert checked["one_coordinate_each"] is True, stage_id
        assert checked["chosen"] is None, stage_id
    # E0 no declara ningún déficit: es el caso tal cual.
    assert stage.STAGE_WITNESSES[stage.AS_AUTHORED].deficits() == {}
    # E2 y E3 declaran los cuatro, cada uno en su coordenada y ninguno repetido.
    for stage_id in (stage.COMPENSATING, stage.RESERVE_SPENT):
        assert len(stage.STAGE_WITNESSES[stage_id].deficits()) == 4, stage_id
    with pytest.raises(stage.NotPartOfThisCandidate):
        stage.check("E9_TERMINAL")


def test_e2_el_reparto_no_cambia_el_producto_de_oferta():
    """La pieza que impide la doble contabilidad POR CONSTRUCCIÓN: la reserva gastada reparte, no agrava."""
    assert stage.intact_reserve() == pytest.approx(2.4)
    for stage_id in (stage.EARLY_COMPENSATED, stage.COMPENSATING, stage.RESERVE_SPENT):
        row = stage.split_supply(stage.STAGE_WITNESSES[stage_id])
        assert row["effective_reserve"] * row["arrival_delivery_ratio"] == pytest.approx(row["supply_product"])
        assert row["the_product_is_unchanged_by_the_split"] is True
    # E3 gasta tres cuartos de la reserva: 2,4 -> 1,35, y la entrega de llegada sube de 0,3542 a 0,6296 para que el
    # producto siga siendo 0,85. El mismo paciente, con menos margen.
    spent = stage.split_supply(stage.STAGE_WITNESSES[stage.RESERVE_SPENT])
    assert spent["effective_reserve"] == pytest.approx(1.35)
    assert spent["arrival_delivery_ratio"] == pytest.approx(0.6296296296, abs=1e-9)
    # Una parte gastada fuera de [0, 1] y un reparto que saque al núcleo de su dominio fallan cerrado.
    import dataclasses
    with pytest.raises(stage.NotPartOfThisCandidate):
        stage.split_supply(dataclasses.replace(stage.STAGE_WITNESSES[stage.COMPENSATING],
                                               reserve_spent_share=1.5))
    with pytest.raises(stage.NotPartOfThisCandidate):
        # Oferta 1,2 con la reserva agotada hasta 1 pediría una entrega de llegada de 1,2, que no existe.
        stage.split_supply(dataclasses.replace(stage.STAGE_WITNESSES[stage.COMPENSATING],
                                               supply_product=1.2, reserve_spent_share=1.0))


@pytest.mark.parametrize("case_id", stage.GI_CASES)
def test_e3_gastar_la_reserva_sola_no_cambia_NADA_de_lo_que_la_deuda_integra(case_id):
    """La medición aislada: se mueve SÓLO la parte gastada, con producto, deuda, llenado y lactato fijos.

    Resultado, en los dos casos y en las tres etapas: la deuda es idéntica a 0,0 y lo único que se mueve es la
    entrega crítica (0,416667 -> 0,740741). Un «estado previo con la reserva gastada» NO es un paciente distinto para
    la dinámica del núcleo de hoy; declararlo además como peor oferta sería contar el mismo déficit dos veces.
    """
    for stage_id in (stage.EARLY_COMPENSATED, stage.COMPENSATING, stage.RESERVE_SPENT):
        row = stage.spending_the_reserve_alone(case_id, stage_id=stage_id)
        assert row["supply_product_held"] is True, stage_id
        assert row["the_debt_is_identical"] is True, (stage_id, row["worst_debt_difference"])
        assert row["worst_debt_difference"] == 0.0, stage_id
        assert row["reserve"] == {"intact": 2.4, "spent": 1.35}
        assert row["critical_delivery"]["intact"] == pytest.approx(0.416667, abs=1e-6)
        assert row["critical_delivery"]["spent"] == pytest.approx(0.740741, abs=1e-6)


@pytest.mark.parametrize("case_id", stage.GI_CASES)
def test_e4_las_etapas_producen_pacientes_distintos_en_los_dos_casos(case_id):
    """Lo que el mandato pide: empezar el encuentro en distintos momentos de la enfermedad, con cifras distintas."""
    rows = {stage_id: stage.course(case_id, stage_id) for stage_id in stage.STAGES}
    # La deuda acumulada ANTES del encuentro separa las cuatro etapas, y es la coordenada que ya existía.
    debts = [rows[s]["debt_at_arrival"] for s in stage.STAGES]
    assert debts == [20.0, 0.0, 120.0, 300.0]
    # Y la deuda al final crece con la etapa: E1 < E0 < E2 < E3.
    assert rows[stage.EARLY_COMPENSATED]["debt_at_the_end"] < rows[stage.AS_AUTHORED]["debt_at_the_end"]
    assert rows[stage.AS_AUTHORED]["debt_at_the_end"] < rows[stage.COMPENSATING]["debt_at_the_end"]
    assert rows[stage.COMPENSATING]["debt_at_the_end"] < rows[stage.RESERVE_SPENT]["debt_at_the_end"]
    # El lactato del final también, que es la consecuencia que un residente VE.
    assert (rows[stage.EARLY_COMPENSATED]["lactate_at_the_end"] < rows[stage.COMPENSATING]["lactate_at_the_end"]
            < rows[stage.RESERVE_SPENT]["lactate_at_the_end"])
    # Y el producto de oferta de E2 y E3 es el mismo: su diferencia NO es oferta.
    assert rows[stage.COMPENSATING]["supply_product"] == pytest.approx(rows[stage.RESERVE_SPENT]["supply_product"])
    # E0 deja el caso EXACTAMENTE como está: ni un campo movido.
    authored, _ = stage.at_stage(case_id, stage.AS_AUTHORED)
    assert rows[stage.AS_AUTHORED]["arrival_delivery_ratio"] == pytest.approx(0.34)
    assert rows[stage.AS_AUTHORED]["extraction_reserve"] == pytest.approx(2.5)
    assert float(authored.arrival_oxygen_debt) == 20.0


def test_e5_la_entrega_relativa_al_arribo_borra_al_paciente_y_solo_el_llenado_lo_distingue():
    """El segundo caso, que FD-A5-04 no recorrió: con el MISMO llenado, los dos pacientes son el mismo en entrega.

    Hb 6,7 contra 6,4 y SpO2 97 contra 96 NO alcanzan la coordenada de entrega, porque es un cociente contra el
    arribo y se cancelan. Lo único del estado previo que separa sus trayectorias es `preload_fraction`.
    """
    measured = stage.preload_is_the_only_differentiator()
    authored = measured["stages"][stage.AS_AUTHORED]
    same = measured["stages"][stage.COMPENSATING]
    assert authored["identical"] is False
    assert authored["worst_delivery_difference"] == pytest.approx(0.214141, abs=1e-5)
    assert authored["preload_fraction"] == {"gi_bleed_57m": 0.35, "gi_bleed_72f": 0.45}
    assert same["identical"] is True and same["worst_delivery_difference"] == 0.0
    assert measured["haemoglobin"] == {"gi_bleed_57m": 6.7, "gi_bleed_72f": 6.4}
    assert measured["arrival_saturation"] == {"gi_bleed_57m": 97.0, "gi_bleed_72f": 96.0}


def test_e6_las_etapas_separan_a_las_OCHO_familias_y_no_solo_a_la_hemorragia(table):
    """Transversal de la decisión 8: la etapa se aplica a las ocho, con sólo lo que cada caso puede llevar.

    Las cinco familias que no declaran `preload_fraction` no lo reciben: la etapa **no lo inventa**, y lo dice. Lo que
    sí separa a las ocho es la coordenada de deuda, que todas tienen.

    Y la limitación, medida: el producto de oferta de las etapas está en la escala de la hemorragia (0,85), así que a
    las cuatro familias que llegan con producto 2,5 incluso E1 les BAJA la oferta. Eso no es un paciente temprano: es
    otro paciente. Una escala de oferta por familia es una decisión clínica y no está tomada.
    """
    rows = {stage_id: stage.across_families(stage_id, table=table) for stage_id in stage.STAGES}
    cannot = {family for family, row in rows[stage.COMPENSATING]["families"].items()
              if row["coordinates_this_case_cannot_carry"]}
    assert cannot == {"acs", "asthma", "pulmonary_edema", "opioid_35m", "opioid_67f"}
    for family in cannot:
        assert "preload_fraction" in rows[stage.COMPENSATING]["families"][family][
            "coordinates_this_case_cannot_carry"][0], family
    # La deuda al arribo separa las cuatro etapas en las ocho familias, por igual.
    for stage_id, expected in ((stage.EARLY_COMPENSATED, 0.0), (stage.COMPENSATING, 120.0),
                               (stage.RESERVE_SPENT, 300.0)):
        for family, row in rows[stage_id]["families"].items():
            assert row["debt_at_arrival"] == expected, (stage_id, family)
    # Y el lactato al final crece de E2 a E3 en las ocho: la consecuencia acumulada se ve en todas.
    for family in sorted(table):
        assert (rows[stage.COMPENSATING]["families"][family]["lactate_at_the_end"]
                < rows[stage.RESERVE_SPENT]["families"][family]["lactate_at_the_end"]), family
    # La limitación: cuatro familias llegan con producto 2,5 y las etapas se lo bajan a 1,0 o 0,85.
    authored = {family: row["supply_product"] for family, row in rows[stage.AS_AUTHORED]["families"].items()}
    assert {family for family, value in authored.items() if value == 2.5} == {
        "asthma", "pulmonary_edema", "opioid_35m", "opioid_67f"}
    for family in ("asthma", "pulmonary_edema", "opioid_35m", "opioid_67f"):
        assert rows[stage.AS_AUTHORED]["families"][family]["debt_at_the_end"] == 0.0, family
        assert rows[stage.EARLY_COMPENSATED]["families"][family]["supply_product"] == pytest.approx(1.0), family
    # Y las cinco que no declaran llenado siguen sin recibirlo: la etapa no sustituye un campo por otro.
    for family in cannot:
        run, anchors, profile, skipped = stage.at_stage_anywhere(family, stage.RESERVE_SPENT, table=table)
        assert anchors.preload_fraction is None, family
        assert len(skipped) == 1, family
    with pytest.raises(stage.NotPartOfThisCandidate):
        stage.at_stage_anywhere("sepsis", stage.COMPENSATING, table=table)
    with pytest.raises(stage.NotPartOfThisCandidate):
        stage.at_stage_anywhere("asthma", "E9_TERMINAL", table=table)
