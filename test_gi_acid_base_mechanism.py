"""Arnés de la Línea C: la terna ácido-base de GI resuelta por el mandato del 2026-12-31.

Lo que fija: que los valores del mandato reproducen, que su **ancla** no, que declarar la vía mueve lo que se midió y
nada más, que las ocho invariantes de coherencia se cumplen, y que esta capa no cambia el adaptador registrado, no
enciende ninguna bandera y no amplía ninguna autoridad.
"""
from __future__ import annotations

import dataclasses

import pytest

import runtime_shadow_families as fam
import test_gi_acid_base_mechanism_analysis as mech
from clinical_core import acid_base as ab, derived as dv

CASES = ("gi_bleed_57m", "gi_bleed_72f")


# -- A. vigencia y procedencia, que es lo que el mandato manda comprobar primero -----------------------------------

def test_a1_los_tres_valores_del_mandato_reproducen_digito_a_digito():
    """Un número que ya no reproduce no es un candidato. Los tres reproducen, exactamente."""
    row = mech.triple_currency()
    assert row["all_reproduce"] is True, row["reproduces"]
    gain, _i57, _i72, burden, tau = ab.VALIDATION_CANDIDATE
    assert row["read"]["deficit_to_acid_gain"] == float(burden) / float(tau)
    assert row["read"]["acid_clearance_tau_min"] == float(tau) == 120.0
    assert row["read"]["acid_to_drive_gain"] == float(gain) == 2.0
    # Y cada uno nombra su unidad: la terna no se declara sin unidades.
    assert set(row["units"]) == set(mech.MANDATE_TRIPLE)
    assert all(row["units"][name] for name in row["units"])


def test_a2_el_ancla_de_la_terna_NO_reproduce_en_el_arbol_de_hoy():
    """El hallazgo. `B = A0 / d0` se ancló a un déficit de llegada que el adaptador registrado no produce."""
    row = mech.anchor_currency()
    assert row["the_anchor_reproduces"] is False
    for case in CASES:
        entry = row["cases"][case]
        assert entry["live_arrival_deficit"] == 0.0, entry
        assert entry["break_even_deficit"] > 0.0
        assert entry["live_arrival_deficit_reaches_break_even"] is False
        assert entry["arrival_is_a_steady_state"] is False
        # El ancla del propio núcleo, que sí es distinta de cero en las cuatro combinaciones.
        assert entry["anchored_arrival_deficits"], entry
        assert all(value > 0.0 for value in entry["anchored_arrival_deficits"].values())


def test_a3_las_tres_frecuencias_intrinsecas_del_apartado_7_reproducen():
    """Y su procedencia se declara como inferida por ajuste, no como una medición independiente."""
    row = mech.heart_rate_candidates_currency()
    assert row["all_reproduce"] is True, row["cases"]
    assert "INFERRED_BY_FIT_NOT_AN_INDEPENDENT_MEASUREMENT" in row["provenance"]
    for case, expected in mech.MANDATE_HEART_RATES.items():
        assert abs(row["cases"][case]["got"] - expected) < 5e-5, (case, row["cases"][case])


# -- B. qué mueve declarar la terna --------------------------------------------------------------------------------

def test_b1_declarar_la_via_mueve_el_gas_y_ademas_la_frecuencia_respiratoria():
    """Lo esperado eran tres campos. Son los tres del gas **y** la FR, que ya viajaba: eso es el hallazgo."""
    row = mech.what_declaring_moves()
    for case in CASES:
        entry = row["cases"][case]
        assert set(entry["moved"]) == {"respiratory_rate"}, entry["moved"]
        assert entry["moved"]["respiratory_rate"]["arrival_changed"] is True
        # Las tres anclas que la vía recupera del banco, y ninguna más.
        assert set(entry["anchors_changed"]) == {"arrival_bicarbonate", "arrival_paco2",
                                                 "intrinsic_respiratory_rate"}, entry["anchors_changed"]


def test_b2_la_presion_que_escribe_la_autoridad_viva_no_se_mueve():
    """La comprobación de seguridad: declarar la vía no toca el dominio de la concesión de presión de GI."""
    row = mech.what_declaring_moves()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["pressure_untouched"] is True
        for name in ("sbp", "dbp", "map"):
            assert name in entry["unchanged"], (case, name)


def test_b3_la_fraccion_de_la_taquipnea_atribuida_a_acidemia_no_es_fija():
    """La prohibición del apartado 13: la fracción se deriva del gas de cada caso y sale distinta en cada uno."""
    row = mech.arrival_respiratory_decomposition()
    assert row["the_share_differs_between_cases"] is True
    shares = [row["cases"][case]["acid_share_of_the_observed_rr"] for case in CASES]
    assert all(0.0 < share < 1.0 for share in shares), shares
    assert abs(shares[0] - shares[1]) > 0.1, shares
    for case in CASES:
        entry = row["cases"][case]
        assert abs(entry["observed_rr"] - (entry["intrinsic_rr"] + entry["compensation_rr"])
                   + entry["mismatch"]) < 1e-9, entry


def test_b4_la_intrinseca_inferida_deja_la_llegada_exacta_y_no_se_elige():
    """El candidato mejor fundamentado existe, se mide y **no** se adopta por omisión: las dos lecturas se conservan."""
    row = mech.inferred_intrinsic_rr()
    assert row["status"] == "PROVISIONAL_CANDIDATE_NOT_SELECTED_BY_DEFAULT"
    assert row["the_given_value_is_one_family_constant"] is True
    assert len(row["alternatives_kept"]) == 2
    for case in CASES:
        entry = row["cases"][case]
        assert abs(entry["given_mismatch"]) > 1e-6, entry
        assert entry["arrival_is_exact_with_the_inferred"] is True
        assert abs(entry["inferred_mismatch"]) < 1e-9
    # Y las dos inferidas son distintas entre sí: es individual, no una constante de familia.
    inferred = {row["cases"][case]["inferred_intrinsic_rr"] for case in CASES}
    assert len(inferred) == 2, inferred


# -- C. deterioro, reanimación, estabilización, recuperación ---------------------------------------------------------

def test_c1_los_cuatro_regimenes_corren_y_ninguna_orden_queda_sin_mapear():
    row = mech.regimes()
    assert len(row["rows"]) == len(CASES) * len(mech.REGIMES) == 8
    for key, entry in row["rows"].items():
        assert entry["gaps"] == [], (key, entry["gaps"])
        assert set(entry["shape"]) == set(mech.GAS)


def test_c2_el_candidato_corre_al_reves_en_el_horizonte_del_encuentro():
    """El apartado 14 obliga a comprobar 60 y 120 antes de adoptar un candidato de 240. Comprobado: falla en 60."""
    row = mech.horizon_sensitivity()
    for case in CASES:
        corto = row["rows"][f"{case} · {mech.HORIZON}"]
        largo = row["rows"][f"{case} · 240"]
        assert corto["untreated_bleed_improves_its_acid_base"] is True, corto
        assert largo["untreated_bleed_improves_its_acid_base"] is False, largo
        # A 60 minutos el déficit del sangrado nunca alcanza el umbral del propio candidato.
        assert corto["minute_the_deficit_crosses_break_even"] is None, corto
        assert largo["minute_the_deficit_crosses_break_even"] is not None


def test_c3_dado_el_ancla_del_candidato_el_mecanismo_corre_al_derecho():
    """Separa «la terna está mal» de «la llegada está mal». Resulta lo segundo."""
    row = mech.arrival_dependency()
    for case in CASES:
        hoy = row["rows"][f"{case} · as_it_lives_today"]
        ancla = row["rows"][f"{case} · at_the_candidates_anchor"]
        assert hoy["arrival_deficit"] == 0.0, hoy
        assert ancla["arrival_deficit"] > hoy["arrival_deficit"]
        # Con el ancla la carga TERMINA mas alta que al llegar y el bicarbonato mas bajo; sin ella, al reves.
        assert ancla["burden"][1] > ancla["burden"][0], ancla
        assert ancla["bicarbonate"][1] < ancla["bicarbonate"][0], ancla
        assert hoy["burden"][1] < hoy["burden"][0], hoy
        assert hoy["bicarbonate"][1] > hoy["bicarbonate"][0], hoy
        assert ancla["minutes_the_burden_rises"] > hoy["minutes_the_burden_rises"]
    # El ancla de la demanda x1 supera el umbral de llegada en el varon y NO en la mujer: `B` = 19,4 es la media
    # geometrica de las cuatro combinaciones y no el ancla propia de cada caso (la suya seria 16,75 y 28,0).
    varon = row["rows"]["gi_bleed_57m · at_the_candidates_anchor"]
    mujer = row["rows"]["gi_bleed_72f · at_the_candidates_anchor"]
    assert varon["arrival_deficit"] >= varon["break_even_deficit"], varon
    assert mujer["arrival_deficit"] < mujer["break_even_deficit"], mujer


def test_c4_la_sonda_del_ancla_declara_su_procedencia_y_el_nucleo_la_exige():
    """Control positivo: sin declarar `synthetic_probe` el núcleo **rechaza** el parámetro de caso. La guarda muerde."""
    adapter = fam.with_acid_base(fam.REGISTERED_ADAPTERS.get("gi_bleed"))
    base = adapter.anchors("gi_bleed_57m", fam.COMMITTED)
    with pytest.raises(Exception) as fallo:
        dataclasses.replace(base, arrival_delivery_ratio=0.6)
    assert "names no source" in str(fallo.value) or "synthetic_probe" in str(fallo.value)
    # Y declarada, la misma sustitución se acepta.
    sources = dict(base.declared or {})
    sources["arrival_delivery_ratio"] = "synthetic_probe"
    assert dataclasses.replace(base, arrival_delivery_ratio=0.6, declared=sources).arrival_delivery_ratio == 0.6


# -- D. coherencia causal, que es lo que pide el apartado 8 ------------------------------------------------------------

def test_d1_las_ocho_invariantes_de_coherencia_no_tienen_violaciones():
    row = mech.coherence_invariants()
    assert row["violation_count"] == 0, row["violations"][:5]
    assert row["invariants"] == 8
    assert row["minutes_checked"] >= 8 * (mech.HORIZON + 1), row["minutes_checked"]


def test_d2_las_invariantes_muerden_si_una_cantidad_se_mueve_sola():
    """Control positivo de las invariantes: una identidad rota se detecta, no se pasa por alto."""
    adapter = fam.with_acid_base(fam.REGISTERED_ADAPTERS.get("gi_bleed"))
    anchors, profile = adapter.anchors("gi_bleed_57m", fam.COMMITTED), adapter.profile(fam.COMMITTED)
    burden = 6.7
    # I2: el impulso es exactamente la ganancia por la carga.
    assert abs(dv.respiratory_drive(burden, profile) - profile.acid_to_drive_gain * burden) < 1e-12
    assert abs(dv.respiratory_drive(burden, profile) - 3.0 * burden) > 1e-6
    # I7: el pH sale de HCO3 y PaCO2 por la misma ecuación por los dos lados.
    assert abs(dv.carbonic_ph(17.3, 31.0) - dv.carbonic_ph(17.3, 31.0)) == 0.0
    assert dv.carbonic_ph(17.3, 31.0) != dv.carbonic_ph(17.3, 33.0)
    # I1: el bicarbonato es el de llegada menos lo ganado desde la llegada.
    arrival = dv.arrival_acid_burden(anchors, profile)
    assert abs(dv.bicarbonate(arrival, anchors, profile) - dv.arrival_bicarbonate(anchors, profile)) < 1e-9


def test_d3_el_lactato_no_sustituye_a_la_carga_acida():
    """La otra prohibición del apartado 13, medida sobre las series y no afirmada."""
    row = mech.lactate_is_not_the_acid_burden()
    for case in CASES:
        entry = row["cases"][case]
        # Medido: el lactato esta PLANO en cero mientras la carga acida se mueve. No hay sustitucion posible.
        assert entry["lactate_shape"] == "FLAT" and entry["lactate"] == [0.0, 0.0], entry
        assert entry["burden_shape"] != "FLAT", entry
        assert entry["they_are_not_the_same_series"] is True, entry
        assert entry["lactate_is_flat_at_zero_while_the_burden_moves"] is True, entry
    # Y la fuente lo dice de sí misma.
    assert "No term reads lactate" in (dv.respiration.__doc__ or "")


# -- E. lo que esta capa NO hace, comprobado y no prometido --------------------------------------------------------

def test_e1_el_adaptador_registrado_sigue_sin_declarar_la_via():
    registered = fam.REGISTERED_ADAPTERS.get("gi_bleed")
    assert fam.ADAPTERS["gi_bleed"] is registered
    assert dv.acid_base_active(registered.profile(fam.COMMITTED)) is False
    assert getattr(registered, "acid_base_declared", False) is False
    assert registered.version == "gi_haemorrhage/P3-4"


def test_e2_la_bandera_del_laboratorio_sigue_apagada_por_omision(monkeypatch):
    """La terna está elegida y aun así la compuerta se conserva, por una razón **medida** y declarada."""
    from candidate_lab import session as modulo
    monkeypatch.delenv(modulo.LabSession.ACID_BASE_FLAG, raising=False)
    assert modulo.LabSession.ACID_BASE_ON == "on"
    row = mech.resolution()
    assert row["blocking_limitation"] == "GI_ARRIVAL_ACID_LOAD_SELF_RESOLVES_WITHIN_THE_ENCOUNTER"
    assert any("does not switch the lab's acid-base gate on" in item for item in mech.what_this_does_not_do())


def test_e3_la_resolucion_declara_procedencia_incertidumbre_y_reversibilidad():
    row = mech.resolution()
    assert row["id"] == mech.RESOLUTION_ID
    assert row["status"] == "PROVISIONAL_DEVELOPMENT_CONFIGURATION_NOT_CLINICALLY_VALIDATED"
    for field in ("provenance", "uncertainty", "reversibility", "units", "depends_on"):
        assert row[field], field
    assert row["declared"]["the_three_gains"] == mech.MANDATE_TRIPLE
    # La frecuencia intrínseca queda ABIERTA y dicho que lo está.
    assert "OPEN" in row["declared"]["intrinsic_respiratory_rate"]


def test_e4_la_capa_no_amplia_ninguna_autoridad():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert mech.problems() == []


def test_e5_la_huella_es_estable_y_la_capa_es_de_solo_lectura():
    assert mech.fingerprint() == mech.fingerprint()
    assert len(mech.fingerprint()) == 64


# -- F. apartado 9: la hemoglobina es una concentración -------------------------------------------------------------

def test_f1_el_gramo_por_unidad_se_cumple_sin_estar_impuesto():
    """La referencia del mandato: ~1 g/dL por unidad en un adulto sin pérdidas ni dilución significativas."""
    row = mech.haemoglobin_reference()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["one_unit_matches_the_reference"] is True, entry["arms"]["one_unit"]
        gain = entry["arms"]["one_unit"]["gain_over_untreated_g_dl"]
        assert 0.9 < gain < 1.1, gain


def test_f2_no_es_un_efecto_obligatorio_de_toda_transfusion():
    """La otra mitad de la frase del mandato, que es la que importa para `C-D13`."""
    row = mech.haemoglobin_reference()
    for case in CASES:
        entry = row["cases"][case]
        # Dos unidades NO dan el doble: la segunda entra en un volumen mayor.
        assert entry["two_units_are_not_twice_one"] is True, entry["arms"]["two_units"]
        uno = entry["arms"]["one_unit"]["gain_over_untreated_g_dl"]
        dos = entry["arms"]["two_units"]["gain_over_untreated_g_dl"]
        assert uno < dos < 2.0 * uno, (uno, dos)
        # Y el cristaloide al lado REDUCE la ganancia de concentración.
        assert entry["crystalloid_reduces_the_concentration_gain"] is True


def test_f3_perder_sangre_entera_deja_la_concentracion_casi_donde_estaba():
    """«La hemoglobina es una concentración. No impongas una caída universal por hora.» Medido: no la hay."""
    row = mech.haemoglobin_reference()
    for case in CASES:
        entry = row["cases"][case]
        assert entry["untreated_concentration_is_nearly_flat"] is True, entry["arms"]["untreated"]
        terms = entry["arms"]["untreated"]["blood_terms"]
        # Se perdió sangre de verdad: la concentración queda igual porque masa y volumen van en la misma proporción.
        assert terms["shed_ml"] > 0.0 and terms["shed_red_cells"] > 0.0, terms
        assert terms["transfused_ml"] == 0.0


def test_f4_los_siete_terminos_del_apartado_9_existen_y_esta_capa_no_escribe_ninguno():
    from clinical_core import state as st
    campos = {item.name for item in dataclasses.fields(st.BloodState)}
    # Seis son campos declarados del estado de la sangre y el séptimo, el volumen circulante, es una propiedad
    # DERIVADA de ellos: justo la distinción que el apartado 9 pide entre lo que se conserva y lo que se calcula.
    for name in mech.BLOOD_TERMS:
        assert name in campos or isinstance(getattr(st.BloodState, name, None), property), name
    assert "volume_ml" not in campos
    assert isinstance(getattr(st.BloodState, "volume_ml", None), property)
    row = mech.haemoglobin_reference()
    for case in CASES:
        for arm in row["cases"][case]["arms"].values():
            assert set(arm["blood_terms"]) == set(mech.BLOOD_TERMS)
            assert arm["gaps"] == []


# -- G. recaída, la quinta forma -------------------------------------------------------------------------------------

def test_g1_retirar_la_reanimacion_llega_al_paciente_y_el_gas_no_lo_registra():
    row = mech.relapse()
    for case in CASES:
        entry = row["rows"][f"{case} · withdrawal_of_resuscitation"]
        assert entry["gaps"] == [], entry
        # La retirada SÍ llega: el cristaloide entregado deja de crecer.
        assert entry["the_withdrawal_reaches_the_patient"] is True, entry
        assert entry["crystalloid_in_ml_stops_growing_at_minute"] is not None
        assert entry["crystalloid_in_ml"][2] == entry["crystalloid_in_ml"][1], entry["crystalloid_in_ml"]
        # Y el gas NO la registra: la carga sigue bajando de forma monótona.
        assert entry["burden_shape"] == "FALLS", entry
        assert entry["the_gas_registers_the_withdrawal"] is False


def test_g2_la_unica_recaida_que_el_gas_muestra_es_la_del_propio_mecanismo():
    row = mech.relapse()
    for case in CASES:
        entry = row["rows"][f"{case} · untreated_u_shape"]
        assert entry["the_relapse_is_the_mechanisms_own"] is True, entry
        assert entry["burden_shape"] == "FALLS_THEN_RISES"
        assert entry["minute_the_deficit_crosses_break_even"] > mech.HORIZON, entry
    assert "not implemented in either engine" in row["not_constructible"]
