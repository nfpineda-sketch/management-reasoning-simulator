"""El edema pulmonar con ventilación no invasiva y descongestión: cada cifra se recalcula y cada «no se tocó» se mide.

LO QUE COMPRUEBAN, por orden:

1. que el núcleo **rechaza** un cambio de mecánica mientras el candidato esté apagado —que es por qué hace falta una
   copia de desarrollo del perfil, y no una preferencia—;
2. que la **intersección** que `R1-04` midió vacía ya **no lo es**, con la cifra de las dos partes;
3. que la VNI **se ve y queda lectura posterior**, y que su región es observable a la resolución de la pantalla;
4. que la **descongestión sigue sin ser observable** entre dos de sus tres testigos, que es `TD-352` sin arreglar;
5. que la **sistólica sigue sin moverse**, que es `FD-FAM2-03` confirmada con los blancos nuevos;
6. que el escritor de la VNI está **topado** por su objetivo y no compone sin techo;
7. que el adaptador registrado **no cambió**: su VNI sigue siendo un hueco declarado.
"""
from __future__ import annotations

import dataclasses

import pytest

import phase5_families as p5
import runtime_shadow as rs
import runtime_shadow_families as fam
from clinical_core import edema_migration as em
from clinical_core import oxygenation_link as ol
from clinical_core import respiratory_mechanics as mc
from clinical_core.provenance import ProvenanceError
from clinical_core.state import CoreInvariantError
from phase5_families import edema_support as es
from test_lineage_gate import lineage_gate  # noqa: F401


# -- 1 · por qué hace falta la copia de desarrollo del perfil -------------------------------------------------------

def test_p5_e01_el_nucleo_rechaza_un_cambio_de_mecanica_con_el_candidato_apagado():
    from clinical_core import edema_reference as er
    from clinical_core.integration import run as core_run
    committed = em.profile()
    assert committed.respiratory_mechanics is False and committed.respiratory_quotient is None
    anchors = er.anchors("midpoint")
    writer = em.writer(em.PROGRESSION[1], 0.0)
    with pytest.raises(ProvenanceError) as error:
        core_run(anchors, (writer, mc.SyntheticMechanics("p5-probe", 1.01, 5)), 10, committed)
    assert "respiratory mechanics candidate is off" in str(error.value)


def test_p5_e02_la_copia_declara_dos_campos_y_el_perfil_comprometido_no_se_mueve():
    adapter = es.PulmonaryEdemaSupportAdapter.development()
    profile = adapter.profile(fam.COMMITTED)
    assert profile.respiratory_mechanics is True
    assert profile.respiratory_quotient == ol.SYNTHETIC_R
    assert em.profile().respiratory_mechanics is False and em.profile().respiratory_quotient is None
    assert fam.ADAPTERS[es.FAMILY].profile(fam.COMMITTED).respiratory_mechanics is False
    # y los dos campos se nombran en la huella de la corrida, no en un comentario
    provenance = " ".join(adapter.snapshot().provenance)
    assert "respiratory_mechanics = True, DECLARED" in provenance
    assert "SYNTHETIC_R" in provenance and str(ol.SYNTHETIC_R) in provenance


# -- 2 · la intersección ya no es vacía -------------------------------------------------------------------------

def test_p5_e03_la_interseccion_que_r1_04_midio_vacia_ya_no_lo_es():
    found = es.intersection()
    assert found["intersection_with_the_registered_adapter"] == []
    assert found["intersection"] == ["nitroglycerin", "niv"]
    assert found["the_registered_adapter_maps"] == ["oxygen"]
    assert "no longer empty" in found["says"]
    assert found["room_source"] == es.ROOM_SOURCE


@pytest.mark.parametrize("kind", ["niv", "nitroglycerin", "nitroglycerin_bolus", "diuretic", "oxygen"])
def test_p5_e04_toda_orden_mapeada_se_ve_y_queda_lectura_posterior(kind):
    found = es.horizon(kind)
    assert found["first_difference"] == 6            # un minuto después de la orden, como toda esta capa
    assert found["later_reading_remains"] is True
    assert found["verdict"] == "it is seen and later reading remains"


def test_p5_e05_solo_la_vni_llega_a_la_mecanica_y_solo_ella_mueve_la_paco2():
    assert "mechanics_efficiency" in es.horizon("niv")["channels_that_moved"]
    assert "paco2" in es.horizon("niv")["channels_that_moved"]
    for kind in ("nitroglycerin", "diuretic", "oxygen"):
        moved = es.horizon(kind)["channels_that_moved"]
        assert "mechanics_efficiency" not in moved, kind
        assert "paco2" not in moved, kind
    # y sólo la descongestión llega al agua pulmonar
    assert "lung_water" in es.horizon("diuretic")["channels_that_moved"]
    assert "lung_water" not in es.horizon("niv")["channels_that_moved"]


# -- 3 · la VNI es observable; 4 · la descongestión no lo es del todo ------------------------------------------------

def test_p5_e06_los_tres_testigos_de_la_vni_se_distinguen_en_la_pantalla():
    found = es.observable_separation("niv")
    assert found["distinct_readings"] == found["distinct_observable_readings"] == 3
    assert found["ordered_by_witness"] == ["LOW", "CENTER_REFERENCE", "HIGH"]
    assert found["span"] == pytest.approx(8.5297, abs=0.001)
    assert found["final_by_witness"]["CENTER_REFERENCE"] == pytest.approx(86.6298, abs=0.001)


def test_p5_e07_la_descongestion_sigue_sin_distinguir_dos_de_sus_tres_testigos():
    """`TD-352`, medida otra vez con el mapeo nuevo: no mejora, y se dice con el número."""
    found = es.observable_separation("diuretic")
    assert found["distinct_readings"] == 3                  # en coma flotante, tres
    assert found["distinct_observable_readings"] == 2       # en la pantalla, dos
    assert found["span"] == 0.0
    assert len(set(found["final_by_witness"].values())) == 1


# -- 5 · la sistólica sigue sin moverse ---------------------------------------------------------------------------

def test_p5_e08_la_sistolica_no_se_mueve_en_ningun_brazo():
    found = es.the_systolic()
    assert found["any_arm_moves_the_systolic"] is False
    assert {row["arrival"] for row in found["by_arm"].values()} == {218.0}
    assert all(row["span"] == 0.0 for row in found["by_arm"].values())
    assert "have no reader" in found["says"]


def test_p5_e09_y_la_frecuencia_respiratoria_del_nucleo_no_es_la_autorizada():
    found = es.the_respiratory_rate()
    assert found["authored_by_the_case"] == 38.0
    assert found["the_core_expresses_at_arrival"] == pytest.approx(18.2884, abs=0.001)
    assert found["difference"] < -19.0


# -- 6 · el escritor está topado y declara sus alternativas --------------------------------------------------------

@pytest.mark.parametrize("name", es.WITNESS_NAMES)
def test_p5_e10_el_nivel_de_la_vni_nunca_pasa_de_su_objetivo(name):
    values = es.witness(name)
    writer = es.NonInvasiveVentilation("p5-niv", 5, values["efficiency_target_multiplier"],
                                       values["onset_tau_min"], values["offset_tau_min"])
    levels = [writer.level_at(minute) for minute in range(0, 241)]
    assert levels[:6] == [1.0] * 6
    assert max(levels) <= values["efficiency_target_multiplier"] + 1e-12
    assert levels[-1] == pytest.approx(values["efficiency_target_multiplier"], rel=1e-6)
    assert all(later >= earlier - 1e-12 for earlier, later in zip(levels, levels[1:]))


def test_p5_e11_una_vni_retirada_devuelve_la_eficiencia_al_arribo():
    values = es.witness("CENTER_REFERENCE")
    writer = es.NonInvasiveVentilation("p5-niv", 5, values["efficiency_target_multiplier"],
                                       values["onset_tau_min"], values["offset_tau_min"], stop_minute=30)
    assert writer.level_at(30) > 1.0
    assert writer.level_at(200) == pytest.approx(1.0, abs=1e-6)


def test_p5_e12_la_forma_descartada_se_nombra_con_la_razon_medida():
    assert set(es.SHAPE_ALTERNATIVES) == {"FIRST_ORDER_APPROACH", "ONE_STEP_AT_THE_START",
                                          "A_CONSTANT_FACTOR_EVERY_MINUTE"}
    assert "1.73 in 60 minutes" in es.SHAPE_ALTERNATIVES["A_CONSTANT_FACTOR_EVERY_MINUTE"]
    # y la cifra de esa razón es verdadera
    assert 1.01 ** 55 == pytest.approx(1.73, abs=0.01)


def test_p5_e13_una_magnitud_fuera_de_la_region_o_un_testigo_que_no_existe_fallan_cerrado():
    with pytest.raises(CoreInvariantError):
        es.witness("MIDDLE")
    assert es.region_problems({"efficiency_target_multiplier": 2.0, "onset_tau_min": 2.5, "offset_tau_min": 2.5})
    assert es.region_problems(es.WITNESSES["CENTER_REFERENCE"]) == []
    with pytest.raises(CoreInvariantError):
        es.NonInvasiveVentilation("p5-niv", 5, 0.9, 2.5, 2.5)        # no empeora la mecánica
    with pytest.raises(CoreInvariantError):
        es.NonInvasiveVentilation("p5-niv", 5, None, 2.5, 2.5)       # sin magnitud declarada
    with pytest.raises(CoreInvariantError):
        es.observable_separation("niv", field="lung_water")          # no es una lectura de la sala


def test_p5_e14_cada_region_lleva_fundamento_alternativa_incertidumbre_y_falsador():
    for name, spec in es.REGION.items():
        assert set(spec) == {"bounds", "unit", "what", "evidence", "assumption", "uncertainty", "confidence",
                             "falsifier"}, name
        assert spec["confidence"] < 0.80, name           # ninguna región estrecha se adopta
        assert len(spec["evidence"]) > 60 and len(spec["falsifier"]) > 30, name
    assert es.PROVISIONAL.startswith("PROVISIONAL_") and "NOT_CLINICALLY_VALIDATED" in es.PROVISIONAL


# -- 7 · nada se tocó -----------------------------------------------------------------------------------------------

def test_p5_e15_el_adaptador_registrado_no_cambio_y_su_vni_sigue_siendo_un_hueco():
    registered = fam.ADAPTERS[es.FAMILY]
    assert registered.version == "pulmonary_edema/P3-141"
    assert sorted(registered.maps) == ["oxygen"]
    assert registered.gaps_declared["niv"] == fam.NIV_GAP
    assert registered.decongestion_witness is None and registered.decongestion_per_min == 0.0
    assert es.FAMILY not in rs.LIVE_FAMILIES
    assert p5.REGISTERS_ANY_ADAPTER is False


def test_p5_e16_el_de_desarrollo_hereda_el_mapeo_del_registrado_y_solo_anade_la_vni():
    adapter = es.PulmonaryEdemaSupportAdapter.development()
    assert isinstance(adapter, fam.PulmonaryEdemaAdapter)
    assert adapter.cases == fam.ADAPTERS[es.FAMILY].cases
    assert set(adapter.maps) - set(fam.ADAPTERS[es.FAMILY].maps) == {"niv", "diuretic", "nitroglycerin",
                                                                      "nitroglycerin_bolus"}
    assert sorted(adapter.gaps_declared) == ["bag_mask", "intubation"]
    assert adapter.version == "pulmonary_edema/P5-1D"


def test_p5_e17_una_segunda_vni_se_declara_y_nunca_se_construye_dos_veces():
    found = es.course(events=[es.order_of("niv", 5), es.order_of("niv", 20, order_id="p5-niv-2"),
                              es.order_of("bag_mask", 30)])
    kinds = sorted(gap["kind"] for gap in found["gaps"])
    assert kinds == ["bag_mask", "niv"]
    niv_gap = next(gap for gap in found["gaps"] if gap["kind"] == "niv")
    assert "already began" in niv_gap["why"]


def test_p5_e18_lo_que_la_vni_hace_y_el_nucleo_no_lee_va_declarado():
    assert set(es.NOT_READ_BY_THE_CORE) == {"recruitment", "work_of_breathing", "preload_unloading", "intolerance"}
    for name, why in es.NOT_READ_BY_THE_CORE.items():
        assert len(why) > 60, name
    assert "faculty decision" in es.NOT_READ_BY_THE_CORE["work_of_breathing"]


def test_p5_e19_dos_corridas_dan_lo_mismo():
    assert es.course(events=[es.order_of("niv", 5)]) == es.course(events=[es.order_of("niv", 5)])


def test_p5_e20_la_cota_inferior_de_la_region_NO_es_un_limite_de_deteccion():
    """La justificación fácil que esta medición desmiente: por debajo de la cota también se ve."""
    found = es.observability_is_not_the_bound()
    assert found["region_lower_bound"] == 1.10
    assert found["the_lower_bound_is_a_detection_limit"] is False
    assert len(found["probes_that_separate"]) == len(found["probes_below_the_region"]) == 4
    assert found["probes_below_the_region"]["1.02"]["difference"] == pytest.approx(1.051, abs=0.01)
    assert "NOT the smallest effect this layer can see" in found["says"]
    assert "NEITHER end is a detection" in es.REGION["efficiency_target_multiplier"]["evidence"]
