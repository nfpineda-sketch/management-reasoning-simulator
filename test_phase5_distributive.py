"""La familia distributiva: la elección medida, la coordenada por fin ejercitada y la frontera que pone el núcleo.

LO QUE COMPRUEBAN, por orden:

1. que la elección entre sepsis y anafilaxia está **medida** con el criterio del encargo, y que **sólo una** se abre;
2. que `TD-344` queda **cerrada por el lado que esta etapa puede cerrar**: la coordenada se mueve y el lector llega;
3. que la arquitectura es la **certificada** —escritor de la enfermedad más señal del tratamiento— y que el escritor
   no reproduce la ecuación de la sala;
4. que la presión de **llegada no cambia** al declarar una carga de arribo, que es el contrato de la composición;
5. que la **guarda del tono del propio núcleo** acota la región, con la cifra, y que la comparación entre las dos
   vías del fármaco sólo es posible donde el núcleo ejecuta las dos;
6. que el segundo caso —el beta-bloqueado, el del hallazgo educativo— **no se puede anclar**, y por qué;
7. que nada se tocó.
"""
from __future__ import annotations

import pytest

import phase5_families as p5
import runtime_shadow as rs
import runtime_shadow_families as fam
from clinical_core import distributive_tone as dt
from clinical_core.state import CoreInvariantError
from phase5_families import arrival
from phase5_families import distributive as di
from test_lineage_gate import lineage_gate  # noqa: F401


# -- 1 · la elección, medida ---------------------------------------------------------------------------------------

def test_p5_d01_la_eleccion_entre_sepsis_y_anafilaxia_esta_medida():
    found = di.the_choice()
    anaphylaxis, sepsis = found["candidates"]["anaphylaxis"], found["candidates"]["sepsis"]
    assert anaphylaxis["in_the_bank"] is True and anaphylaxis["cases"] == 2
    assert anaphylaxis["best_arrival_distinct_courses"] == 3
    assert anaphylaxis["passes_the_single_sequence_gate"] is True
    assert anaphylaxis["common_pathways_moved"] == 9
    assert sepsis["in_the_bank"] is False and sepsis["cases"] == 0
    assert sepsis["best_arrival_distinct_courses"] is None
    assert found["chosen"] == di.CHOSEN == "anaphylaxis"
    assert found["not_chosen"] == di.NOT_CHOSEN == "sepsis"


def test_p5_d02_la_anafilaxia_pasa_las_DOS_medidas_que_ninguna_candidata_pasaba_junta():
    """`TD-353`: ninguna familia candidata pasaba a la vez las dos medidas publicadas. Ésta sí, medido."""
    import test_next_family_analysis as nfa
    arrivals = nfa.arrivals_of(di.FAMILY)
    assert arrivals["best_arrival_distinct_courses"] >= nfa.MINIMUM_DISTINGUISHABLE_MANAGEMENTS
    # y por la otra medida mueve más vías comunes que cualquiera de las publicadas (ACS 6, GI 5, embolia 5)
    assert di.pathways_moved()["common_pathways_moved"] > 6


def test_p5_d03_solo_una_familia_distributiva_se_abre():
    assert "anaphylaxis" in p5.OPENED_FOR_DEVELOPMENT
    assert "sepsis" not in p5.OPENED_FOR_DEVELOPMENT
    assert di.NOT_CHOSEN not in fam.ADAPTERS


# -- 2 · la coordenada de `TD-344`, ejercitada -----------------------------------------------------------------

def test_p5_d04_la_segunda_entrada_del_cortocircuito_se_mueve_por_fin():
    found = di.unset_coordinate_now_exercised()
    assert found["moved"] is True
    assert found["span"] > 0.5
    assert found["the_committed_profiles_are_untouched"] is True
    assert dt.NEW_AUX == "vasodilatory_burden" and dt.NEW_PROFILE_FIELD == "vasodilatory_burden_to_tone_gain"


def test_p5_d05_el_nucleo_refusa_la_carga_si_su_lector_sigue_sin_declararse():
    """Lo que hace honesta la medición anterior: sin el lector, el núcleo no deja escribir la coordenada."""
    import dataclasses
    from clinical_core import acs_reference as ar
    from clinical_core.integration import run as core_run
    from clinical_core.provenance import ProvenanceError
    anchors = arrival.anchors(di.FAMILY, "anaphylaxis_29f")
    committed = ar.common_profile()
    assert committed.vasodilatory_burden_to_tone_gain is None
    writer = di.DistributiveAdapter.development().writers("anaphylaxis_29f", fam.COMMITTED)[0]
    with pytest.raises(ProvenanceError) as error:
        core_run(anchors, (writer,), 5, committed)
    assert "vasodilatory burden" in str(error.value) and "UNSET" in str(error.value)


# -- 3 · la arquitectura certificada ------------------------------------------------------------------------------

def test_p5_d06_la_adrenalina_publica_una_senal_y_no_escribe_nada():
    from clinical_core import derived as dv
    adapter = di.DistributiveAdapter.development()
    anchors = adapter.anchors("anaphylaxis_29f", fam.COMMITTED)
    profile = adapter.profile(fam.COMMITTED)
    state = dv.arrival_state(anchors, profile)
    drug = di.IntramuscularAdrenaline("p5-epi", 6)
    assert [signal.name for signal in drug.signals(6)] == [di.ADRENALINE_GIVEN]
    assert drug.signals(5) == ()
    contribution = drug.contribute(state, 6, (), anchors, profile)
    assert contribution.deltas == () and contribution.vasodilation == () and contribution.vasoconstriction == ()
    assert contribution.blood == () and contribution.mechanics == ()
    assert len(contribution.events) == 1


def test_p5_d07_la_reaccion_escribe_una_sola_coordenada_y_la_oye_por_la_interfaz_del_nucleo():
    from clinical_core import derived as dv
    from clinical_core.integration import Signal
    adapter = di.DistributiveAdapter.development()
    reaction = adapter.writers("anaphylaxis_29f", fam.COMMITTED)[0]
    assert reaction.responds_to == frozenset({di.ADRENALINE_GIVEN})
    anchors, profile = adapter.anchors("anaphylaxis_29f", fam.COMMITTED), adapter.profile(fam.COMMITTED)
    state = dv.arrival_state(anchors, profile)
    contribution = reaction.contribute(state, 1, (), anchors, profile)
    assert contribution.deltas == () and contribution.vasoconstriction == () and contribution.blood == ()
    assert len(contribution.vasodilation) == 1
    # y una señal que no declara se rechaza por nombre
    with pytest.raises(Exception):
        reaction.heard((Signal("made_up", reaction.source, 1),), "made_up")


def test_p5_d08_la_cinetica_del_farmaco_es_la_APROBADA_de_la_sala():
    import anaphylaxis_reaction as room
    reaction = di.DistributiveAdapter.development().writers("anaphylaxis_29f", fam.COMMITTED)[0]
    assert reaction.progression_per_min == room.PROGRESSION_PER_MIN
    assert reaction.im_uptake_per_min == room.IM_UPTAKE_PER_MIN
    assert reaction.effect_per_dose == room.EFFECT_PER_DOSE
    assert reaction.relief_per_min == room.RELIEF_PER_MIN
    assert reaction.clearance_per_min == room.CLEARANCE_PER_MIN
    assert reaction.resolved_below == room.RESOLVED
    assert len(di.ROOM_APPROVED) == 7
    # y la respuesta beta-bloqueada también
    assert di.DistributiveAdapter.development().responsiveness("anaphylaxis_63m_betablocked") == \
        room.BETA_BLOCKED_RESPONSE


def test_p5_d09_el_nucleo_no_reproduce_la_ecuacion_de_la_sala_y_la_diferencia_se_publica():
    found = di.the_untreated_course()
    assert found["core_sbp_drop"] == pytest.approx(14.4365, abs=0.01)
    assert found["the_room_would_drop"] == 30.0
    assert found["core_sbp_drop"] != found["the_room_would_drop"]
    assert "never as a target this stage fitted" in found["says"]
    assert "must not reproduce" in di.WHAT_THE_CORE_MUST_NOT_REPRODUCE


def test_p5_d10_la_unica_magnitud_nueva_es_una_y_su_centro_es_la_identidad():
    assert sorted(di.REGION) == ["burden_per_severity", "burden_to_tone_gain"]
    assert di.WITNESSES["CENTER_REFERENCE"]["burden_per_severity"] == 1.0           # la identidad
    # la segunda no es de esta familia: sus dos extremos son las sondas que el propio núcleo declara
    assert di.REGION["burden_to_tone_gain"]["bounds"] == (dt.OTHER_TONE_GAIN, dt.TONE_GAIN) == (0.4, 1.0)
    for name, spec in di.REGION.items():
        assert set(spec) == {"bounds", "unit", "what", "evidence", "assumption", "uncertainty", "confidence",
                             "falsifier"}, name
        assert spec["confidence"] < 0.80, name
    assert di.PROVISIONAL.startswith("PROVISIONAL_")


# -- 4 · la presión de llegada no cambia --------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["LOW", "CENTER_REFERENCE"])
def test_p5_d11_declarar_una_carga_de_arribo_no_cambia_la_presion_de_llegada(name):
    authored = arrival.truth(di.FAMILY, "anaphylaxis_29f")
    rows = di.course(witness_name=name, minutes=5)["rows"]
    assert rows[0]["sbp"] == float(authored["sbp"]) == 84.0
    assert rows[0]["dbp"] == float(authored["dbp"]) == 46.0
    assert rows[0]["vasodilatory_burden"] > 0.0        # y sin embargo la carga está declarada


def test_p5_d12_la_carga_de_arribo_sale_de_la_gravedad_autorizada_y_no_de_un_numero_por_caso():
    adapter = di.DistributiveAdapter.development()
    assert adapter.authored_severity("anaphylaxis_29f") == 1.0
    assert adapter.authored_severity("anaphylaxis_63m_betablocked") == 1.15
    anchors = adapter.anchors("anaphylaxis_29f", fam.COMMITTED)
    assert anchors.arrival_vasodilatory_burden == pytest.approx(
        1.0 * di.WITNESSES["CENTER_REFERENCE"]["burden_per_severity"])


# -- 5 · la frontera que pone el propio núcleo --------------------------------------------------------------------

def test_p5_d13_la_guarda_del_tono_acota_la_region_y_la_parte_ejecutable_se_mide():
    found = di.guard_feasibility()
    assert found["of"] == 6 and found["admissible_count"] == 3
    assert found["crosses"]["HIGH/RELIEVES_THE_BURDEN"]["runs"] is False
    assert found["crosses"]["HIGH/RELIEVES_THE_BURDEN"]["refused_by_the_tone_guard"] is True
    assert found["crosses"]["CENTER_REFERENCE/ADDS_VASOCONSTRICTOR_SUPPORT"]["refused_by_the_tone_guard"] is True
    assert found["crosses"]["LOW/ADDS_VASOCONSTRICTOR_SUPPORT"]["runs"] is True
    assert found["crosses"]["CENTER_REFERENCE/RELIEVES_THE_BURDEN"]["runs"] is True
    assert "never chosen" in found["says"]
    assert "4.5 against T's guard of 3.0" in di.ADMISSIBLE_NOTE


def test_p5_d14_las_dos_vias_del_farmaco_se_comparan_donde_el_nucleo_ejecuta_las_dos():
    found = di.drug_path_comparison()
    assert found["witness"] == di.COMPARABLE_WITNESS == "LOW"
    assert found["chosen"] is None
    assert found["both_are_seen"] is True
    relief, support = found["by_path"]["RELIEVES_THE_BURDEN"], found["by_path"]["ADDS_VASOCONSTRICTOR_SUPPORT"]
    assert relief["the_coordinate_it_writes"] == "vasodilatory_burden"
    assert support["the_coordinate_it_writes"] == "vasoconstrictor_support"
    # el hallazgo clínico de la comparación: el soporte llega antes y más alto, y luego cae por debajo del arribo
    assert support["minute_of_the_best_map"] < relief["minute_of_the_best_map"]
    assert support["best_map"] > relief["best_map"]
    assert support["map_at_the_end"] < support["map_at_arrival"] < relief["map_at_the_end"] + 0.01
    assert len(di.DRUG_PATH_ALTERNATIVES) == 3 and "BOTH_AT_ONCE" in di.DRUG_PATH_ALTERNATIVES


def test_p5_d15_la_sensibilidad_separa_los_testigos_en_el_pico_y_no_en_el_final():
    found = di.witness_separation()
    assert found["measured_witnesses"] == ["CENTER_REFERENCE", "LOW"]
    assert list(found["refused_by_the_core"]) == ["HIGH"]
    assert found["distinct_readings"] == 2
    assert found["span"] < 0.01 and found["peak_span"] > 4.0
    assert "separate at the PEAK" in found["says"]


# -- 6 · el caso beta-bloqueado no se puede anclar ----------------------------------------------------------------

def test_p5_d16_el_segundo_caso_no_se_ancla_y_el_motivo_va_por_nombre():
    adapter = di.DistributiveAdapter.development()
    refusals = adapter.arrival_refusals("anaphylaxis_63m_betablocked")
    assert refusals == ["only a sinus arrival is anchored: the case declares rhythm 'AF'"]
    assert adapter.arrival_refusals("anaphylaxis_29f") == []
    with pytest.raises(arrival.ArrivalNotAnchorable):
        di.course("anaphylaxis_63m_betablocked")
    # y la respuesta beta-bloqueada SÍ está mapeada: lo que falta es el arribo, no el mecanismo
    assert adapter.responsiveness("anaphylaxis_63m_betablocked") == 0.35
    assert adapter.beta_blocked("anaphylaxis_63m_betablocked") is True


# -- 7 · los huecos y lo que no se tocó ---------------------------------------------------------------------------

def test_p5_d17_el_adaptador_mapea_tres_ordenes_y_declara_seis_huecos():
    adapter = di.DistributiveAdapter.development()
    assert sorted(adapter.maps) == ["epinephrine_im", "fluid", "oxygen"]
    assert sorted(adapter.gaps_declared) == ["bag_mask", "bronchodilator", "glucagon", "intubation", "niv", "steroid"]
    for kind, why in adapter.gaps_declared.items():
        assert len(why) > 40, kind
    assert adapter.NOT_READ["epinephrine_im"] == ("dose_mg", "route", "site")


def test_p5_d18_una_orden_no_mapeada_se_declara_y_el_cristaloide_usa_la_implementacion_comun():
    from clinical_core.interventions.fluids import Crystalloid
    import family_engine
    found = di.course(events=[di.adrenaline(), di.crystalloid(), di.order_of("glucagon", 10),
                              di.order_of("steroid", 12), di.order_of("reassessment", 15)])
    assert sorted(gap["kind"] for gap in found["gaps"]) == ["glucagon", "steroid"]
    adapter = di.DistributiveAdapter.development()
    built, _ = adapter.interventions([di.crystalloid()])
    bag = next(item for item in built if isinstance(item, Crystalloid))
    from clinical_core import legacy_adapter
    assert bag.effective_ml_per_ml == pytest.approx(
        float(family_engine.GI_BLEED["crystalloid_per_ml"]) * legacy_adapter.LEGACY_ML_PER_CIRCULATION_UNIT)
    assert bag.transient_share == float(family_engine.GI_BLEED["crystalloid_transient"])
    assert bag.leak_tau_min == float(family_engine.GI_BLEED["crystalloid_leak_tau_min"])


def test_p5_d19_la_familia_no_esta_registrada_ni_viva_y_los_perfiles_comprometidos_siguen_sin_el_lector():
    assert di.FAMILY not in fam.ADAPTERS
    assert di.FAMILY not in rs.LIVE_FAMILIES
    assert rs.LIVE_FAMILIES == ("gi_bleed", "opioid")
    assert di.DistributiveAdapter.live is False
    for name, adapter in fam.ADAPTERS.items():
        assert getattr(adapter.profile(fam.COMMITTED), "vasodilatory_burden_to_tone_gain", None) is None, name
    assert p5.REGISTERS_ANY_ADAPTER is False and p5.CHOSEN_MAGNITUDE is None


def test_p5_d20_un_testigo_o_una_via_que_no_existen_fallan_cerrado():
    with pytest.raises(CoreInvariantError):
        di.witness("MIDDLE")
    with pytest.raises(CoreInvariantError):
        di.DistributiveAdapter.development(drug_path="BOTH_AT_ONCE")
    assert di.region_problems({"burden_per_severity": 3.0, "burden_to_tone_gain": 0.7})
    assert di.region_problems(di.WITNESSES["CENTER_REFERENCE"]) == []
    with pytest.raises(CoreInvariantError):
        di.AnaphylacticReaction("p5-x", 1.0, 1.0, 0.03, 0.55, 0.16, 1.4, 0.955)     # absorción fuera de [0, 1]


def test_p5_d21_dos_corridas_dan_lo_mismo():
    assert di.course(events=[di.adrenaline()]) == di.course(events=[di.adrenaline()])


def test_p5_d22_la_via_alternativa_sin_caso_falla_cerrada_en_vez_de_tomar_el_primero():
    """El escritor de la vía alternativa lleva la respuesta del receptor en su construcción, y ésa es del caso."""
    sin_caso = di.DistributiveAdapter.development(drug_path="ADDS_VASOCONSTRICTOR_SUPPORT")
    assert sin_caso.case_id is None
    with pytest.raises(CoreInvariantError) as error:
        sin_caso.interventions([di.adrenaline()])
    assert "no declara ninguno" in str(error.value)
    con_caso = di.DistributiveAdapter.development(drug_path="ADDS_VASOCONSTRICTOR_SUPPORT",
                                                  case_id="anaphylaxis_63m_betablocked")
    built, _ = con_caso.interventions([di.adrenaline()])
    writer = next(item for item in built if isinstance(item, di.AdrenalineVasoconstrictorSupport))
    assert writer.responsiveness == 0.35          # la del caso, no la del primero de la lista
    with pytest.raises(CoreInvariantError):
        di.DistributiveAdapter.development(case_id="anaphylaxis_99z")
