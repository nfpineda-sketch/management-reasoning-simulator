"""La discrepancia de frecuencia de llegada. Punto 2 del mandato nocturno del 2026-12-29."""

from __future__ import annotations

import pytest

import test_arrival_rate_discrepancy_analysis as r


def test_a1_la_medicion_no_tiene_defectos():
    assert r.discrepancy_problems() == []


def test_b1_la_banda_intrinseca_es_una_incertidumbre_declarada_no_un_relleno():
    """El núcleo lo dice de sí mismo: «candidate uncertainty, never identified»."""
    import clinical_core.arrival_severity as severity
    source = (severity.__doc__ or "") + repr(getattr(severity, "DECISIONS", "")) + repr(vars(severity).get("CONTEXT", ""))
    assert "60 / 80 / 100" in source, "la banda candidata debe estar declarada en el propio núcleo"
    assert "never identified" in source or "never identified or approved" in source
    assert r.DECLARED_BAND == (60.0, 80.0, 100.0)


def test_b2_la_banda_se_topa_con_la_observada_en_cuatro_casos():
    diagnosis = r.the_diagnosis()
    assert diagnosis["capped_by_the_observed"] == ("acs_54m_inferior", "bradycardia_ccb_68m", "opioid_35m",
                                                   "opioid_67f")
    assert diagnosis["at_the_bands_midpoint"] == ("acs_66f_nonst", "asthma_24f", "asthma_49m",
                                                 "pulmonary_embolism_33f", "pulmonary_embolism_61m")
    assert diagnosis["no_intrinsic_at_all"] == ("bradycardia_avb3_78f",)


def test_b3_los_huecos_sin_explicar_son_de_22_a_52_por_minuto():
    gaps = r.the_diagnosis()["unexplained_gaps_bpm"]
    assert gaps == {"asthma_49m": 52.0, "asthma_24f": 46.0, "pulmonary_embolism_61m": 52.0,
                    "pulmonary_embolism_33f": 44.0, "acs_66f_nonst": 22.0}


def test_c1_el_canal_simpatico_SI_existe_y_esto_corrige_una_lectura_anterior():
    """**Corrección:** `docs/PHASE7_ARRIVAL_HEART_RATE.md` dijo que no tenía campo. Sí lo tiene."""
    diagnosis = r.the_diagnosis()
    assert diagnosis["the_channel_exists_and_is_connected"] is True
    assert "sympathetic_increment" in diagnosis["the_channel"]
    assert "se corrige aquí" in diagnosis["this_corrects_an_earlier_reading"]
    import clinical_core.derived as dv
    assert callable(dv.sympathetic_drive) and callable(dv.sympathetic_increment)


def test_c2_el_impulso_varia_entre_pacientes_y_en_el_asma_vale_cero():
    channel = r.sympathetic_channel()
    assert channel["the_drive_varies_between_patients"] is True
    assert channel["asthma_drive_is_zero"] is True
    per_case = channel["per_case"]
    assert per_case["pulmonary_embolism_61m"]["sympathetic_drive"] == 0.6315
    assert per_case["acs_54m_inferior"]["sympathetic_drive"] == 0.1556
    assert per_case["asthma_49m"]["sympathetic_drive"] == 0.0


def test_c3_lo_que_falta_es_la_entrada_y_es_la_misma_deuda_que_TD_606():
    """El lector que conectaría el distress al impulso es `distress_to_sympathetic_gain`."""
    diagnosis = r.the_diagnosis()
    assert "TD-606" in diagnosis["what_is_missing_is_its_input"]
    channel = r.sympathetic_channel()
    assert channel["no_case_declares_a_respiratory_distress"] is True
    assert channel["no_case_declares_a_chronotropic_reserve"] is True
    import clinical_core.derived as dv
    import runtime_shadow_families as fam
    profile = fam.ADAPTERS["asthma"].profile("midpoint")
    assert getattr(profile, "distress_to_sympathetic_gain", None) is None, \
        "si alguien declara la ganancia simpática, esta medición cambia y hay que rehacerla"


def test_d1_no_se_tapa_el_salto_igualando_la_intrinseca_a_la_observada():
    """«No introduzcas la frecuencia de ingreso como basal simplemente porque es el único valor disponible.»"""
    diagnosis = r.the_diagnosis()
    assert "sería inventar un basal" in diagnosis["why_not_just_cap_it_to_the_observed"]
    assert "destruiría la banda de incertidumbre" in diagnosis["why_not_just_cap_it_to_the_observed"]
    nots = r.what_this_does_not_do()
    assert any("no iguala la intrínseca a la observada" in text for text in nots)
    assert any("no declara ninguna reserva cronotrópica" in text for text in nots)


def test_d2_el_veredicto_de_transferencia_no_se_funda_en_la_magnitud():
    """La condición es **estructural** (la banda topada), no «el salto es pequeño»."""
    verdict = r.transferability_verdict()
    assert verdict["ready_because_the_band_is_capped"] == ("acs_54m_inferior", "bradycardia_ccb_68m",
                                                          "opioid_35m", "opioid_67f")
    assert len(verdict["blocked_by_declared_uncertainty"]) == 6
    assert "no es un defecto que reparar" in verdict["the_block_is_correct"]
    assert "nadie identificó" in verdict["the_block_is_correct"]
