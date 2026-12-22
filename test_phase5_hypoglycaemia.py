"""La hipoglucemia sobre el núcleo común: cada cifra del documento se vuelve a calcular, y cada «no se tocó» se mide.

LO QUE COMPRUEBAN, por orden:

1. que el canal de glucosa del núcleo **se mueve** —que es lo que faltaba para que el lector de la Enmienda 5 tuviera
   algo que leer— y que el curso que produce **reproduce exactamente** la tabla aprobada de la sala donde ésta publica
   un número;
2. que los dos escritores viven **fuera** del núcleo, escriben **un solo** canal y nada más;
3. que la regla de composición de la enmienda **no se puede decidir en esta familia**, y por qué, con el número;
4. que el **piso neurológico del arribo** impide que la recuperación se vea, que es el hallazgo material de esta línea;
5. que el adaptador **declara sus huecos** en vez de rellenarlos, y que no está registrado;
6. que la familia **no pasa** la compuerta de la secuencia única, medido y no supuesto.
"""
from __future__ import annotations

import dataclasses

import pytest

import phase5_families as p5
import runtime_shadow as rs
import runtime_shadow_families as fam
from clinical_core import cerebral_substrate as cs
from clinical_core import derived as dv
from clinical_core.state import Channel
from phase5_families import arrival
from phase5_families import hypoglycaemia as hy
from test_lineage_gate import lineage_gate  # noqa: F401


# -- 1 · el canal se mueve, y el curso es el de la tabla aprobada ----------------------------------------------------

@pytest.mark.parametrize("case_id", hy.CASES)
def test_p5_h01_los_tres_casos_se_anclan_y_la_glucemia_de_arribo_es_la_autorizada(case_id):
    anchors = arrival.anchors(hy.FAMILY, case_id)
    authored = arrival.truth(hy.FAMILY, case_id)
    assert anchors.glucose == float(authored["glucose_mg_dl"])
    assert arrival.refusals(hy.FAMILY, case_id) == []


@pytest.mark.parametrize("case_id", hy.CASES)
def test_p5_h02_el_canal_de_glucosa_del_nucleo_se_mueve_en_esta_familia(case_id):
    """Lo que el ciclo anterior midió como imposible: el canal no se movía en ninguna corrida publicada."""
    import development_cerebral as dc
    found = hy.course(case_id, [hy.dextrose_order()])
    values = [row["glucose"] for row in found["rows"]]
    assert max(values) - min(values) > 0.0
    assert dc.SUBSTRATE_CHANNEL == "glucose"
    # Con el perfil comprometido el lector no existe: la carga vale 0 aunque el canal se mueva, y eso es el
    # contrato de omisión de la enmienda. Declarado un mapeo candidato, el lector llega a algo.
    assert all(row["substrate_burden"] == 0.0 for row in found["rows"])
    declared = hy.course(case_id, [hy.dextrose_order()], mapping=hy.LINEAR_BETWEEN_THE_ROOM_THRESHOLDS)
    assert any(row["substrate_burden"] > 0.0 for row in declared["rows"])
    assert [row["glucose"] for row in declared["rows"]] == values      # el lector no cambia la fisiología


@pytest.mark.parametrize("case_id,minute,expected", [
    ("hypoglycemia_76f", 20, 126.0), ("hypoglycemia_76f", 60, 102.0), ("hypoglycemia_76f", 100, 78.0),
    ("hypoglycemia_28m", 10, 133.2), ("hypoglycemia_28m", 60, 129.2)])
def test_p5_h03_el_curso_del_nucleo_reproduce_la_tabla_aprobada_de_la_sala(case_id, minute, expected):
    """El control de esta línea: con las magnitudes aprobadas, el núcleo da el curso que la sala publica."""
    rows = {row["minute"]: row for row in hy.course(case_id, [hy.dextrose_order()], minutes=120)["rows"]}
    assert rows[minute]["glucose"] == pytest.approx(expected, abs=0.05)


@pytest.mark.parametrize("case_id,minute,expected", [("hypoglycemia_28m", 20, 32.4), ("hypoglycemia_28m", 40, 30.8)])
def test_p5_h04_y_tambien_el_curso_sin_tratar(case_id, minute, expected):
    rows = {row["minute"]: row for row in hy.course(case_id, [], minutes=60)["rows"]}
    assert rows[minute]["glucose"] == pytest.approx(expected, abs=0.05)


def test_p5_h05_la_causa_de_cada_caso_es_la_regla_del_motor_y_no_una_heuristica():
    adapter = hy.HypoglycaemiaAdapter.development()
    assert adapter.cause_of("hypoglycemia_76f") == "sulfonylurea"
    assert adapter.cause_of("hypoglycemia_28m") == adapter.cause_of("hypoglycemia_54m_thiamine") == \
        "insulin_or_fasting"
    rates = {case: adapter.writers(case, fam.COMMITTED)[0].mg_dl_per_min for case in hy.CASES}
    assert rates["hypoglycemia_76f"] == hy.ROOM_APPROVED["sulfonylurea_fall_mg_dl_per_min"][0] == 0.6
    assert rates["hypoglycemia_28m"] == hy.ROOM_APPROVED["spontaneous_fall_mg_dl_per_min"][0] == 0.08


# -- 2 · los escritores: fuera del núcleo, un solo canal ----------------------------------------------------------

def test_p5_h06_los_escritores_no_viven_en_el_nucleo_y_escriben_un_solo_canal():
    import inspect
    for writer in (hy.GlycaemicFall, hy.DextroseBolus):
        assert "clinical_core" not in inspect.getfile(writer)
    anchors = arrival.anchors(hy.FAMILY, "hypoglycemia_28m")
    profile = hy.common_profile()
    state = dv.arrival_state(anchors, profile)
    for writer in (hy.GlycaemicFall("p5-a", 0.08), hy.DextroseBolus("p5-b", 0, 25.0, 4.0, 10.0)):
        contribution = writer.contribute(state, 1, (), anchors, profile)
        assert {delta.channel for delta in contribution.deltas} == {Channel.GLUCOSE}
        assert contribution.blood == () and contribution.mechanics == () and contribution.vasodilation == ()
        assert contribution.transitions == () and contribution.demand == ()


def test_p5_h07_una_tasa_o_una_cantidad_no_representable_falla_cerrada():
    from clinical_core.state import CoreInvariantError
    for bad in (0.0, -1.0, float("nan")):
        with pytest.raises(CoreInvariantError):
            hy.GlycaemicFall("p5-bad", bad)
    with pytest.raises(CoreInvariantError):
        hy.DextroseBolus("p5-bad", 0, 0.0, 4.0, 10.0)
    with pytest.raises(CoreInvariantError):
        hy.witnesses("MIDDLE")


def test_p5_h08_el_bolo_entrega_sus_gramos_a_la_tasa_aprobada_y_no_mas():
    bolus = hy.DextroseBolus("p5-d", 5, 25.0, 4.0, 10.0)
    given = [bolus.grams_in(minute) for minute in range(0, 12)]
    assert given[:6] == [0.0] * 6                      # actúa desde el minuto siguiente a la orden
    assert sum(given) == pytest.approx(25.0)
    assert max(given) <= hy.ROOM_APPROVED["dextrose_grams_per_min"][0]


# -- 3 · la regla de composición, medida y no elegida -------------------------------------------------------------

@pytest.mark.parametrize("case_id", hy.CASES)
def test_p5_h09_las_tres_reglas_dan_UNA_lectura_en_esta_familia_y_se_dice_por_que(case_id):
    found = hy.rule_separation(case_id)
    assert found["distinct_readings"] == 1
    assert found["minutes_with_both_burdens_positive"] == 0
    assert found["minutes_with_a_positive_delivery_burden"] == 0
    assert found["minutes_with_a_positive_substrate"] > 0
    assert "the delivery burden is zero in every minute" in found["says"]


def test_p5_h10_pero_las_tres_reglas_si_son_funciones_distintas_y_el_par_se_declara_sintetico():
    found = hy.rules_as_functions()
    assert found["distinct"] == 3
    assert found["by_rule"] == {"MAXIMUM": 0.8, "BOUNDED_SUM": 1.0, "OXYGEN_PRIORITY": 0.4}
    assert "not a case" in found["it_is_not_a_patient"]


def test_p5_h11_ninguna_regla_ni_mapeo_ni_ganancia_queda_elegido():
    assert set(hy.RULES) == set(cs.REVERSIBLE_RULES)
    assert p5.CHOSEN_MAGNITUDE is None
    assert hy.PROVISIONAL.startswith("PROVISIONAL_")
    for name in ("what_is_approved", "what_is_provisional", "alternative_considered", "sensitivity", "falsifier"):
        assert len(hy.PROVISIONAL_GROUNDING[name]) > 40, name


@pytest.mark.parametrize("mapping,agree,disagree", [(hy.LINEAR_BETWEEN_THE_ROOM_THRESHOLDS, 82, 24),
                                                     (hy.KNOTTED_AT_THE_ROOM_THRESHOLDS, 92, 14)])
def test_p5_h12_los_dos_mapeos_candidatos_se_miden_contra_la_escala_de_la_sala(mapping, agree, disagree):
    found = hy.mapping_against_the_room(mapping)
    assert (found["agree"], found["disagree"]) == (agree, disagree)
    assert found["worst_gap"] == 1                     # nunca se separan más de una categoría
    assert found["measured_at"] == agree + disagree


# -- 4 · el piso del arribo: el hallazgo material --------------------------------------------------------------------

@pytest.mark.parametrize("case_id,floor", [("hypoglycemia_28m", 0.25), ("hypoglycemia_76f", 0.50),
                                            ("hypoglycemia_54m_thiamine", 0.25)])
def test_p5_h13_el_piso_del_arribo_impide_que_la_recuperacion_se_vea(case_id, floor):
    found = hy.floor_blocks_recovery(case_id)
    assert found["neurologic_floor"] == floor
    assert found["core_reads_alert_in"] == 0
    assert found["room_reads_alert_in"] == 55
    assert found["the_substrate_burden_returns_to_zero"] is True
    assert found["lowest_core_level_after_correction"] >= 1
    assert "the READING does not" in found["says"]


def test_p5_h14_y_el_piso_es_exactamente_el_del_nivel_de_consciencia_del_arribo():
    from clinical_core import systemic_consciousness as sc
    for case_id in hy.CASES:
        anchors = arrival.anchors(hy.FAMILY, case_id)
        assert hy.floor_blocks_recovery(case_id)["neurologic_floor"] == \
            sc.ARRIVAL_FLOOR[anchors.consciousness_level]


# -- 5 · el adaptador declara sus huecos y no está registrado ------------------------------------------------------

def test_p5_h15_el_adaptador_declara_siete_huecos_y_mapea_dos_ordenes():
    adapter = hy.HypoglycaemiaAdapter.development()
    assert sorted(adapter.maps) == ["dextrose", "oxygen"]
    assert len(adapter.gaps_declared) == 7
    assert set(adapter.gaps_declared) == {"glucagon", "octreotide", "thiamine", "oral_carbohydrate",
                                          "dextrose_infusion", "vascular_access", "fluid"}
    for kind, why in adapter.gaps_declared.items():
        assert len(why) > 40, kind
    assert adapter.NOT_READ["dextrose"] == ("route", "concentration_percent")


def test_p5_h16_una_orden_no_mapeada_se_declara_y_nunca_se_cae_en_silencio():
    found = hy.course("hypoglycemia_54m_thiamine",
                      [hy.dextrose_order(), hy.order_of("thiamine", 10), hy.order_of("glucagon", 15),
                       hy.order_of("reassessment", 20)])
    kinds = sorted(gap["kind"] for gap in found["gaps"])
    assert kinds == ["glucagon", "thiamine"]           # la reevaluación no es fisiológica y no es un hueco
    for gap in found["gaps"]:
        assert gap["why"] == hy.HypoglycaemiaAdapter.gaps_declared[gap["kind"]]


def test_p5_h17_la_familia_no_esta_registrada_ni_viva():
    assert hy.FAMILY not in fam.ADAPTERS
    assert hy.FAMILY not in rs.LIVE_FAMILIES
    assert hy.HypoglycaemiaAdapter.live is False
    assert p5.REGISTERS_ANY_ADAPTER is False


def test_p5_h18_lo_que_la_sala_muestra_y_el_nucleo_no_lee_va_declarado():
    assert len(hy.NOT_READ_BY_THE_CORE) == 5
    for name, why in hy.NOT_READ_BY_THE_CORE.items():
        assert len(why) > 50, name


# -- 6 · la compuerta de la secuencia única -------------------------------------------------------------------------

def test_p5_h19_la_familia_no_pasa_la_compuerta_de_la_secuencia_unica_y_el_numero_lo_dice():
    import test_next_family_analysis as nfa
    measured = nfa.arrivals_of(hy.FAMILY)
    assert measured["best_arrival_distinct_courses"] == 1 < nfa.MINIMUM_DISTINGUISHABLE_MANAGEMENTS
    with pytest.raises(nfa.SingleObservableSequenceRefused):
        nfa.distinguishable_managements(hy.FAMILY)
    assert all(row["managements_the_room_distinguishes_from_waiting"] == ["dextrose"]
               for row in measured["arrivals"])


# -- 7 · nada se tocó ---------------------------------------------------------------------------------------------

def test_p5_h20_el_perfil_comprometido_sigue_sin_los_tres_campos_de_la_enmienda_5():
    committed = hy.common_profile()
    assert committed.cerebral_glucose_mapping is None and committed.cerebral_glucose_gain is None
    assert committed.reversible_load_rule is None
    assert cs.reader_active(committed) is False
    candidate = hy.candidate_profile(hy.LINEAR_BETWEEN_THE_ROOM_THRESHOLDS, rule="MAXIMUM")
    assert cs.reader_active(candidate) is True
    assert hy.common_profile() == committed            # la copia no tocó el original
    assert dv.DEFAULT_PROFILE.cerebral_glucose_mapping is None


def test_p5_h21_dos_corridas_dan_lo_mismo():
    assert hy.course("hypoglycemia_76f", [hy.dextrose_order()]) == \
        hy.course("hypoglycemia_76f", [hy.dextrose_order()])


@pytest.mark.parametrize("case_id", hy.CASES)
def test_p5_h22_la_sensibilidad_a_los_testigos_esta_medida_y_no_prometida(case_id):
    """La marca de provisional promete sensibilidad: aquí está, sobre lo que la sala muestra."""
    found = hy.witness_separation(case_id)
    assert found["the_centre_is_the_approved_table"] is True
    assert found["scales"] == {"LOW": 0.5, "CENTER_REFERENCE": 1.0, "HIGH": 2.0}
    assert found["distinct_glucose_readings_on_the_screen"] == 3
    assert found["span_of_the_final_glucose"] > 90.0


@pytest.mark.parametrize("case_id", hy.CASES)
def test_p5_h23_y_esa_magnitud_no_cambia_NADA_de_lo_que_el_nucleo_lee_como_consciencia(case_id):
    """La confirmación por el otro lado de `TD-391`: la glucemia es muy sensible al testigo y la lectura de la
    consciencia es idéntica en los tres, porque el piso del arribo la fija."""
    found = hy.witness_separation(case_id)
    assert found["distinct_consciousness_readings"] == 1
    assert found["distinct_glucose_readings_on_the_screen"] == 3
