"""Fija lo medido sobre los pacientes experimentales con mecanismos concurrentes.

Punto 5 del mandato nocturno del 2026-12-29. Ninguna de estas pruebas aprueba un parámetro, declara un caso en el
banco ni amplía ninguna autoridad.
"""

from __future__ import annotations

import pytest

import pathlib

import test_concurrent_mechanisms_analysis as m


# -- A: un paciente experimental no es un caso ---------------------------------------------------------------

def test_a1_no_esta_en_el_banco_y_ninguna_pantalla_puede_abrirlo():
    assert "NOT_IN_THE_BANK" in m.NOT_A_CASE and "NOT_OPENABLE" in m.NOT_A_CASE
    source = pathlib.Path("clinical_cases.py").read_text()
    assert "concurrent_mechanisms" not in source and "test_concurrent" not in source


def test_a2_ninguna_magnitud_se_inventa_cada_una_se_copia_de_un_caso_que_ya_la_declara():
    for name, spec in m.MECHANISMS.items():
        family, case_id = spec["copied_from"]
        assert case_id, name
        assert spec["fields"], name
    assert any("no inventa ninguna magnitud" in t for t in m.what_this_does_not_do())


def test_a3_la_procedencia_viaja_y_lo_que_el_nucleo_no_deja_declarar_no_se_falsea():
    """El núcleo valida la procedencia: tres fuentes, nueve campos. Los dos anclajes ácido-base **no** están entre
    ellos, y en vez de inventarles una fuente para que pasen la guarda, se declara que no se puede."""
    p = m.provenance_travels()
    assert p["all_are_synthetic_probes"] is True
    assert p["fields_the_core_will_not_let_us_declare"] == ("arrival_bicarbonate", "arrival_paco2")
    assert p["and_that_is_not_falsified"] is True
    assert "arrival_bicarbonate" not in m.DECLARABLE_BY_THE_CORE


# -- B: sin los escritores no hay experimento ----------------------------------------------------------------

def test_b1_el_paciente_base_necesita_el_mecanismo_de_su_enfermedad():
    """Medido: corrido sin los escritores del adaptador, el paciente de GI **no mueve un solo observable** en 61
    minutos. Añadirle mecanismos concurrentes a un paciente congelado mide exactamente nada."""
    anchors, profile = m._base_anchors()
    frozen = m._course(anchors, profile, writers=())
    alive = m._course(anchors, profile)
    assert frozen[0]["sbp"] == frozen[-1]["sbp"]
    assert alive[-1]["sbp"] < alive[0]["sbp"] - 10.0, (alive[0]["sbp"], alive[-1]["sbp"])


# -- C: la composición, medida con sus ablaciones -------------------------------------------------------------

def test_c1_la_obstruccion_mueve_siete_observables_incluida_la_consciencia():
    r = m.the_inert_mechanism()["obstruction"]
    assert r["inert"] is False and r["observables_it_moves"] == 7
    assert r["deltas"]["sbp"] < -13.0
    assert r["deltas"]["consciousness_level"] == 1


def test_c2_dos_de_los_tres_mecanismos_son_inertes_en_este_paciente():
    inert = m.the_inert_mechanism()
    assert inert["reduced_pump"]["inert"] is True and inert["reduced_pump"]["observables_it_moves"] == 0
    assert inert["acid_base_declared"]["inert"] is True


def test_c3_un_mecanismo_inerte_no_se_declara_compuesto():
    """Defecto reparado: el clasificador devolvía `ADDS_UP` cuando uno de los dos deltas era cero, porque
    `0 + x == x`. Eso declaraba composición donde sólo actúa un mecanismo."""
    for pair, per in m.do_they_compose().items():
        verdicts = {r["verdict"] for r in per.values() if r["verdict"] != "NOT_DERIVED"}
        assert not any(v == "ADDS_UP" for v in verdicts), (pair, verdicts)
        assert any(v.startswith("ONLY_ONE_ACTS_THE_OTHER_IS_INERT:") for v in verdicts), (pair, verdicts)


# -- D: lo que GI realmente necesita ---------------------------------------------------------------------------

def test_d1_la_hipotesis_de_los_dos_anclajes_quedo_refutada_por_la_medicion():
    r = m.what_gi_actually_lacks()
    assert r["hypothesis_is"] == "REFUTED_BY_MEASUREMENT"
    assert r["with_only_the_two_anchors"] == "the core still refuses"
    assert r["what_is_actually_missing"] == ("deficit_to_acid_gain", "acid_clearance_tau_min",
                                             "acid_to_drive_gain")
    assert all(v is None for v in r["gi_values_today"].values())


def test_d2_la_sonda_deriva_pero_no_elige_nada():
    r = m.what_gi_actually_lacks()
    assert r["with_the_gains_copied_as_a_probe"]["derives"] is True
    assert r["with_the_gains_copied_as_a_probe"]["paco2_at_arrival"] == 33.0
    assert r["the_gains_are_not_chosen"] is True
    assert r["decision"] == "CLINICAL_AND_PENDING"
    assert "no qué debe salir" in r["why_copying_is_not_a_choice"]


@pytest.mark.real_core_lineage
def test_d3_no_toca_el_nucleo_ni_amplia_autoridad():
    """*[`TD-1301`, 2026-12-31: aqui estaba escrito `rs.CORE_LINEAGE[-1].version_id == "PHASE2_AMENDMENT_7"`. Es un pin
    al **miembro mas nuevo** del linaje --la forma que `TD-1000` ya midio-- y la OCTAVA enmienda lo rompio sin que esta
    capa tocara el nucleo ni ampliara nada. Lo que el titulo afirma, y lo unico que esta prueba necesita, es que esta
    capa **no mueve** el nucleo: o sea que el activo sigue siendo un CANDIDATO, sin autoridad en tiempo de ejecucion. Se
    comprueba sobre el estado REAL (marca `real_core_lineage`, porque la vista previa hace leer `CERTIFIED` justamente
    esa version). La etapa sobre la que se midio, la septima, se sigue comprobando **como miembro** del linaje.]*"""
    import runtime_shadow as rs
    import runtime_shadow_evidence as ev
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    veredicto = ev.core_lineage_verdict()
    assert veredicto["active_core"] == rs.CORE_LINEAGE[-1].version_id
    # *[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* La octava enmienda quedó certificada por el apartado 4
    # del mandato, así que «el activo sigue siendo un CANDIDATO» caducó. Lo que el título afirma --que esta capa no
    # mueve el núcleo ni amplía autoridad-- no depende de ese estado y lo sostiene la aserción de la bandera, que no
    # se toca. Lo que se exige ahora es que el estado del veredicto sea el que el REGISTRO del miembro activo dice,
    # leído de él, que es la forma que no envejece con la etapa siguiente.
    import runtime_shadow_evidence as ev2
    assert veredicto["status"] == ev2.successor_status(rs.CORE_LINEAGE[-1])
    assert veredicto["active_core_certified"] is (veredicto["status"] == rs.CERTIFIED)
    assert "PHASE2_AMENDMENT_7" in {version.version_id for version in rs.CORE_LINEAGE}
    assert any("no edita `clinical_core/`" in t for t in m.what_this_does_not_do())
