"""La PaCO2 publicada en la capa. Punto 4 del mandato nocturno del 2026-12-29 (`TD-605`)."""

from __future__ import annotations

import pytest

import runtime_respiratory_view as rv
import test_respiratory_observable_publication_analysis as r


def test_a1_la_medicion_no_tiene_defectos():
    assert r.publication_problems() == []


def test_a2_publicar_no_edita_el_nucleo_ni_abre_una_enmienda():
    """La decisión de arquitectura: el núcleo ya calculaba la PaCO2; la capa la expone."""
    import clinical_core.derived as dv
    assert callable(dv.respiration), "si el núcleo no la calculara, esta capa sería física nueva"
    assert set(rv.THE_TWO_THAT_WERE_MISSING) <= set(rv.PUBLISHED)
    assert len(rv.PUBLISHED) == 10
    assert "no edita `clinical_core/`" in rv.GOVERNANCE or "no añade física" in rv.GOVERNANCE
    import runtime_shadow as rs
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert "no es concederle autoridad" in rv.NOT_AUTHORITY


def test_a3_el_censo_de_modulos_raiz_sube_exactamente_en_uno():
    """`runtime_respiratory_view.py` es un módulo raíz nuevo de la capa: 369 → 370, y se dice."""
    import test_physiology_provenance as prov
    assert prov.reader_census()["application_root_modules"] == 370, \
        "el censo debe reflejar el módulo nuevo de la capa, no esconderlo"


def test_b1_el_deterioro_del_asma_es_hipercapnico_no_hipoxemico():
    """**La causa de fondo del 0/11 del asma:** su deterioro no llega a ningún observable publicado."""
    finding = r.the_hypercapnic_finding()
    assert finding["the_app_shows_the_one_thing_that_does_not_move"] is True
    severe = finding["per_case"]["asthma_49m"]
    assert severe["spo2_samples"] == [89.0] * 5, "la SpO2 no se mueve ni una décima en 60 minutos"
    assert severe["paco2_span"] == (95.62, 105.69)
    assert severe["ph_span"] == (7.026, 6.983), "un pH de 6,98 es acidosis respiratoria grave"
    mild = finding["per_case"]["asthma_24f"]
    assert mild["spo2_samples"] == [90.0] * 5
    assert mild["paco2_span"] == (48.69, 59.47)


def test_b2_el_agotamiento_progresa_en_las_dos_familias_obstructivas():
    rows = r.measured()
    for case, data in rows["asthma"]["cases"].items():
        exhaustion = data["exhaustion"]
        assert exhaustion["efficiency_falls_monotonically"] is True, case
        assert exhaustion["paco2_rises_monotonically"] is True, case
        assert exhaustion["no_new_time_constant"] is True


def test_b3_la_compensacion_ventilatoria_se_consume_donde_la_hay():
    """`asthma_24f` arranca compensando (0,2143) y se queda en 0,1232; el severo nunca compensó."""
    rows = r.measured()["asthma"]["cases"]
    mild = rows["asthma_24f"]["exhaustion"]
    assert mild["compensation_is_consumed"] is True
    assert mild["compensation_span"] == (0.2143, 0.1232)
    severe = rows["asthma_49m"]["exhaustion"]
    assert severe["compensation_span"] == (0.0, 0.0), "el severo ya no tiene compensación que dar"
    assert severe["compensation_is_consumed"] is False


def test_c1_el_oxigeno_corrige_la_hipoxemia_y_no_la_hipercapnia():
    """Clínicamente correcto: sube la SpO2 en todos y deja la PaCO2 quieta, salvo donde hay impulso hipoxémico."""
    rows = r.oxygen_response()
    moved_spo2 = [k for k, v in rows.items() if "error" not in v and v["spo2_moved"]]
    assert len(moved_spo2) == 7, f"el oxígeno debe subir la SpO2 en los siete casos, movió en {len(moved_spo2)}"
    moved_paco2 = sorted(k for k, v in rows.items() if "error" not in v and v["paco2_moved"])
    assert moved_paco2 == ["pulmonary_embolism:pulmonary_embolism_61m"], \
        "sólo donde el oxígeno alivia el impulso hipoxémico debe moverse la PaCO2"
    assert rows["asthma:asthma_49m"]["spo2"] == (89.0, 94.7)
    assert rows["asthma:asthma_49m"]["paco2"] == (105.69, 105.69)


def test_c2_el_opioide_esta_en_hipercapnia_severa_y_tampoco_se_ve():
    rows = r.oxygen_response()
    assert rows["opioid:opioid_35m"]["paco2"][0] == 93.21
    assert rows["opioid:opioid_67f"]["paco2"][0] == 82.4
    assert rows["opioid:opioid_35m"]["paco2_moved"] is False


def test_d1_el_broncodilatador_no_esta_mapeado_y_se_declara():
    gap = r.bronchodilator_gap()
    assert gap["mapped"] == ("oxygen",)
    assert gap["the_bronchodilator_is_not_mapped"] is True
    assert "decisión docente" in gap["what_it_would_need"], "mapearlo exige una magnitud: no se inventa"


def test_e1_la_capa_solo_lee():
    nots = rv.what_this_does_not_do()
    assert any("no edita `clinical_core/`" in text for text in nots)
    assert any("no concede autoridad" in text for text in nots)
    assert any("no declara ninguna ganancia" in text for text in r.what_this_does_not_do())
