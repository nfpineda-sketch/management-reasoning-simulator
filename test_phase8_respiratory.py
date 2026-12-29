"""Fase 8: pacientes respiratorios completos. Punto 4 del mandato del 2026-12-29.

Ninguna prueba de aquí aprueba una magnitud, elige un testigo, publica un observable ni edita el núcleo.
"""
from __future__ import annotations

import pytest

import phase8_respiratory.dimensions as dim
import phase8_respiratory.distress as ds
import phase8_respiratory.exhaustion as ex
import phase8_respiratory.patients as P
import test_phase8_respiratory_analysis as r


def test_a1_la_medicion_no_tiene_defectos():
    assert r.analysis_problems() == []


# ------------------------------------------------------------------ A. TD-605, comprobada

def test_b1_la_PaCO2_NO_llega_al_derivado_y_TD605_no_esta_cerrada_como_promete():
    """El encargo pide comprobarlo midiendo. Medido: no llega, y hay que decirlo."""
    state = r.td605_state()
    assert state["paco2_reaches_the_derived_view"] is False
    assert state["ph_reaches_the_derived_view"] is False
    assert "paco2" in state["the_layer_function_publishes_the_ten"], "la función de capa sí la publica"
    assert len(state["the_layer_function_publishes_the_ten"]) == 10
    assert "NO ESTÁ CERRADA" in state["verdict"]


def test_b2_nadie_fuera_del_codigo_de_prueba_importa_la_capa_que_publicaria():
    """Lo que falta no es la función: es el camino desde un paciente hasta una pantalla."""
    state = r.td605_state()
    assert state["who_imports_the_layer"], "si nadie la importara, ni siquiera habría medición"
    assert state["every_importer_is_test_code"] is True


# ------------------------------------------------------------------ B. el análisis dimensional

def test_c1_la_ganancia_respiratoria_NO_es_adimensional_y_el_documento_publicado_se_corrige():
    row = dim.READER_DIMENSIONS["distress_to_respiratory_drive_gain"]
    assert "adimensional" in row["published_claim"]
    assert row["measured"] == "(respiraciones/min) / (unidad de distress)"
    assert "FALSA" in row["verdict"]
    import clinical_core.derived as dv
    provenance = dv.PARAMETERS["distress_to_respiratory_drive_gain"][1]
    assert "breaths/min-equivalent" in provenance, "citado del propio núcleo, no de mi memoria"
    assert "per unit of the common respiratory distress" in provenance


def test_c2_el_impulso_respiratorio_comparte_unidad_con_su_saturacion_por_construccion():
    """`rate_from_drive` divide el impulso por la saturación dentro de una exponencial: un exponente no lleva unidad."""
    import clinical_core.derived as dv
    assert "exp(-drive / S)" in dv.rate_from_drive.__doc__
    assert "breaths/min-equivalent" in dv.respiratory_drive.__doc__


def test_c3_solo_el_producto_ganancia_por_distress_es_identificable():
    """Dos candidatos con el mismo producto dan EXACTAMENTE el mismo paciente: medido, no argumentado."""
    import dataclasses as dc
    import clinical_core.integration as integration
    import clinical_core.derived as dv
    case = "asthma_49m"
    anchors, profile, writers = P.base(case)
    reference, product = None, 0.8209805 * 25.0
    for gain in (25.0, 50.0, 12.5):
        tuned = dc.replace(profile, distress_to_respiratory_drive_gain=gain)
        moved = dc.replace(anchors, arrival_respiratory_distress=product / gain)
        state = integration.run(moved, writers, 3, tuned).states[-1]
        breath = dv.respiration(state, moved, tuned)
        row = (round(breath.respiratory_rate, 9), round(breath.paco2, 9), round(breath.ph, 9))
        if reference is None:
            reference = row
        assert row == reference, f"ganancia {gain}: el paciente cambió, luego el producto no era lo identificable"
    assert any("PRODUCTO" in text for text in dim.IDENTIFIABILITY)


def test_c4_la_literatura_no_puede_fijar_la_ganancia_y_se_dice_por_que():
    assert any("20,2 %" in text for text in ds.WHY_THE_LITERATURE_CANNOT_FIX_THE_GAIN)
    assert any("ORDEN DE MAGNITUD" in text for text in ds.WHY_THE_LITERATURE_CANNOT_FIX_THE_GAIN)
    assert any("pmc.ncbi.nlm.nih.gov" in text for text in ds.LITERATURE_ACCESS), "el host exacto, no «la red»"
    assert any("NO permiten verificar una cita textual" in text for text in ds.LITERATURE_ACCESS)


# ------------------------------------------------------------------ C. el paciente declarado contra el que corre

def test_d1_la_PaCO2_publicada_esta_equivocada_por_el_factor_EXACTO_del_impulso_que_falta():
    """El hallazgo material: 95,62 no es fisiología del asma, es 51,0 x (30 / 16)."""
    rows = r.the_paco2_is_the_rate_gap()
    for case, row in rows.items():
        assert row["the_two_ratios_are_the_same"], case
    assert rows["asthma_49m"]["authored_paco2"] == 51.0
    assert rows["asthma_49m"]["core_paco2"] == 95.625
    assert rows["asthma_49m"]["error_mmhg"] == 44.62
    assert rows["asthma_49m"]["paco2_ratio"] == 1.875 == rows["asthma_49m"]["rate_ratio"]
    assert rows["asthma_24f"]["error_mmhg"] == 17.69


def test_d2_en_el_caso_compensado_el_signo_clinico_esta_invertido():
    """El banco lo declara hipocápnico (31 mmHg, el asmático que hiperventila) y el núcleo lo publica hipercápnico."""
    rows = r.the_sign_is_inverted()
    assert rows["asthma_24f"]["sign_is_inverted"] is True
    assert rows["asthma_24f"]["authored_is_hypocapnic"] is True
    assert rows["asthma_24f"]["core_is_hypercapnic_throughout"] is True
    assert rows["asthma_49m"]["sign_is_inverted"] is False, "el severo sí es hipercápnico, sólo que por 44 mmHg de más"


def test_d3_la_frecuencia_que_cae_es_lavado_de_acido_y_NO_agotamiento():
    """Corrige la lectura publicada: el curso es idéntico sin el escritor de la enfermedad."""
    rows = r.the_falling_rate_is_acid_washout()
    assert rows["asthma_24f"]["rate_falls"] is True
    for case, row in rows.items():
        assert row["rate_identical_without_the_disease_writer"] is True, case
        assert row["burden_identical_without_the_disease_writer"] is True, case


def test_d4_el_caso_severo_llega_sin_ningun_impulso_respiratorio():
    """Carga ácida 0, impulso hipoxémico UNSET y distress 0: un asma severa respirando a su frecuencia intrínseca."""
    yardstick = r.the_yardstick()["asthma_49m"]
    assert yardstick["acid_drive"] == 0.0
    assert yardstick["distress_share_needed"] == yardstick["respiratory_drive_needed"] == 20.5245
    gaps = r.arrival_gaps()["asthma_49m"]
    assert gaps["respiratory_rate"]["difference"] == -14.0
    assert gaps["heart_rate"]["difference"] == -52.0


# ------------------------------------------------------------------ D. los candidatos, sobre pacientes completos

def test_e1_la_consistencia_de_llegada_reproduce_EXACTAMENTE_el_paciente_autorizado():
    """C1 pone la frecuencia y la PaCO2 de llegada en lo que el banco declara, y sin ninguna magnitud nueva."""
    for case, rate, paco2 in (("asthma_49m", 30.0, 51.0), ("asthma_24f", 34.0, 31.0)):
        arrival = r.candidate_courses()[(ds.C1.name, case)]["arrival"]
        assert arrival["respiratory_rate"] == rate, case
        assert arrival["paco2"] == paco2, case
    assert ds.C1.new_magnitudes == (), "si introdujera una magnitud, este candidato perdería su razón de ser"


def test_e2_ningun_candidato_introduce_una_magnitud_salvo_el_que_lo_declara():
    introduce = {c.name: c.new_magnitudes for c in ds.CANDIDATES if c.new_magnitudes}
    assert set(introduce) == {ds.C4.name}, introduce
    assert introduce[ds.C4.name] == ("distress_to_respiratory_drive_gain = 1.0",)
    for candidate in ds.CANDIDATES:
        assert candidate.uncertainty, candidate.name


def test_e2b_ninguna_magnitud_nueva_NO_quiere_decir_sobre_magnitudes_aprobadas():
    """La constante que C1 lee está marcada `provisional`, y el candidato lo declara en vez de esconderlo."""
    import clinical_core.derived as dv
    assert dv.PARAMETERS["rr_drive_saturation"][0] == "provisional"
    assert any("provisional" in text and "no aprobada" in text for text in ds.C1.uncertainty)
    assert dv.PARAMETERS["hr_per_sympathetic_drive"][0] == "adopted"
    assert "family_engine._surface" in dv.PARAMETERS["hr_per_sympathetic_drive"][1]
    assert any("motor heredado" in text for text in ds.C2.uncertainty)


def test_e3_las_ganancias_pequenas_quedan_descartadas_POR_MEDICION():
    """C4 y C5 mueven la frecuencia menos de dos respiraciones por minuto: no son candidatos, son contraste."""
    for name in (ds.C4.name, ds.C5.name):
        for case in P.CASES:
            covered = r.the_yardstick()[case]["covered"][name]
            assert covered["rate_share"] < 0.35, (name, case, covered)
    for case in P.CASES:
        assert r.the_yardstick()[case]["covered"][ds.C1.name]["rate_share"] == 1.0, case


def test_e4_la_taquicardia_se_cubre_solo_en_parte_y_no_se_disimula():
    """La identidad entre activaciones lleva la FC a 100,2 y 104,8 contra 132 y 126 declaradas."""
    covered = {case: r.the_yardstick()[case]["covered"][ds.C2.name] for case in P.CASES}
    assert covered["asthma_49m"]["hr_reached"] == 100.2
    assert covered["asthma_24f"]["hr_reached"] == 104.8
    for case, row in covered.items():
        assert 0.3 < row["hr_share"] < 0.6, (case, row)
    assert any("NUMEROLOGÍA" in text for text in ds.C2.uncertainty)


def test_e5_los_dos_lectores_son_independientes_y_se_mide():
    """C1 (sólo respiratorio) deja la FC en la intrínseca; C2 la mueve sin tocar la frecuencia respiratoria."""
    for case in P.CASES:
        only_respiratory = r.candidate_courses()[(ds.C1.name, case)]["arrival"]
        both = r.candidate_courses()[(ds.C2.name, case)]["arrival"]
        assert only_respiratory["heart_rate"] == 80.0, case
        assert both["respiratory_rate"] == only_respiratory["respiratory_rate"], case
        assert both["heart_rate"] > only_respiratory["heart_rate"], case


def test_e6_el_candidato_de_la_carga_rompe_una_ortogonalidad_y_lo_declara():
    assert ds.C3.afferent_rule == "one_minus_efficiency"
    assert any("ORTOGONALIDAD" in text or "ROMPE" in text for text in ds.C3.uncertainty)


def test_e7_la_regla_declarada_falla_cerrado_porque_no_hay_valor_docente():
    """«declared» es la decisión pendiente, y el código no la rellena por su cuenta."""
    declared = ds.DistressCandidate("X", "declared", "saturation", "zero", ((ds.MODELLING, "x"),), ("x",), ())
    anchors, profile, _writers = P.base("asthma_49m")
    with pytest.raises(ValueError, match="NO HAY NINGUNO"):
        ds.arrival_distress(declared, anchors, profile, 0.0)


def test_e8_aplicar_un_candidato_no_muta_nada():
    anchors, profile, _writers = P.base("asthma_49m")
    before = (anchors.arrival_respiratory_distress, profile.distress_to_respiratory_drive_gain,
              profile.distress_to_sympathetic_gain)
    ds.apply(ds.C2, anchors, profile, P.arrival_acid_drive("asthma_49m"))
    assert (anchors.arrival_respiratory_distress, profile.distress_to_respiratory_drive_gain,
            profile.distress_to_sympathetic_gain) == before == (0.0, None, None)


# ------------------------------------------------------------------ E. lo que sigue inerte

def test_f1_la_saturacion_y_la_consciencia_no_se_mueven_en_NINGUN_candidato():
    inert = r.the_inert_observables()
    assert inert["spo2_moved_in"] == []
    assert inert["consciousness_moved_in"] == []
    assert inert["transmission_in_the_asthma_profile"] is None


def test_f2_la_region_de_la_transmision_es_CONDICIONAL_y_no_se_traslada_al_asma():
    inert = r.the_inert_observables()
    assert inert["transmission_classification"] == "CONDITIONAL_DEVELOPMENT_REGION"
    assert "valid only there" in inert["and_it_does_not_transfer"]
    assert "NO se adopta" in inert["and_it_does_not_transfer"]


# ------------------------------------------------------------------ F. el agotamiento respiratorio

def test_g1_la_banda_de_testigos_se_RE_DERIVA_de_su_regla_y_no_esta_tecleada():
    band = r.witness_band()
    assert band["problems"] == []
    assert sorted(band["stored"]) == sorted(band["derived"]) == ["CENTER_REFERENCE", "HIGH", "LOW"]
    assert ex.WITNESS_RULE["status"].startswith("CONVENCIÓN DECLARADA")
    assert "NO UNA IDENTIFICACIÓN" in ex.WITNESS_RULE["status"]


def test_g2_el_indice_de_carga_no_introduce_ninguna_magnitud_y_su_referencia_es_uno_exacto():
    assert ex.load_index(16.0, 16.0, 1.0) == 1.0
    assert ex.load_index(32.0, 16.0, 1.0) == 2.0
    assert ex.load_index(16.0, 16.0, 0.5) == 2.0
    with pytest.raises(Exception):
        ex.load_index(16.0, 16.0, 0.0)
    assert "no transporta el umbral publicado" in ex.load_index.__doc__ \
        or "no es trasladable" in ex.load_index.__doc__


def test_g3_la_forma_absoluta_DIVERGE_y_por_eso_se_descarta():
    """No se esconde el primer intento: se mide que el núcleo acaba refusando el factor."""
    refused = [key for key, row in r.exhaustion_courses().items()
               if key[3] == ex.ABSOLUTE_EXCESS and row["refused"]]
    assert len(refused) == 6, refused
    # Medido, y más amplio de lo que un primer vistazo supondría: diverge en el testigo CENTRAL y en el alto, nunca
    # en el bajo. Los seis casos que NO se refusan con esos dos testigos son justamente aquéllos en los que el
    # agotamiento ni siquiera engancha (`test_g7`), de modo que la forma absoluta falla **siempre que actúa**.
    assert sorted({key[2] for key in refused}) == ["CENTER_REFERENCE", "HIGH"], refused
    assert not [key for key in refused if key[2] == "LOW"]
    assert "DESCARTADA POR MEDICION" in ex.FORM_VERDICTS[ex.ABSOLUTE_EXCESS]


def test_g4_la_forma_acotada_no_se_refusa_en_ningun_testigo():
    bounded = {key: row for key, row in r.exhaustion_courses().items() if key[3] == ex.BOUNDED_FRACTION}
    assert bounded
    assert [key for key, row in bounded.items() if row["refused"]] == []


def test_g5_el_agotamiento_convierte_la_compensacion_en_PaCO2_que_sube():
    """Lo que el encargo pide del mecanismo: con C1 y el testigo central la PaCO2 sube mucho más que sin él."""
    rows = r.exhaustion_courses()
    sin = r.candidate_courses()[(ds.C1.name, "asthma_49m")]["paco2"]
    con = rows[(ds.C1.name, "asthma_49m", "CENTER_REFERENCE", ex.BOUNDED_FRACTION)]["paco2"]
    assert sin == (51.0, 56.46)
    assert con[0] == 51.0 and con[1] > sin[1] + 5.0, (sin, con)


def test_g6_el_testigo_alto_queda_excluido_por_implausibilidad_clinica_MEDIDA():
    high = r.exhaustion_courses()[(ds.C1.name, "asthma_49m", "HIGH", ex.BOUNDED_FRACTION)]
    assert high["paco2"][1] > 300.0, high["paco2"]
    assert high["ph"][1] < 6.6, high["ph"]
    assert any("no es un paciente" in text for text in ex.UNCERTAINTY)


def test_g7_sin_impulso_respiratorio_el_agotamiento_NI_SIQUIERA_ENGANCHA():
    """Mecanismos concurrentes y dependientes: en el caso compensado sin distress los tres testigos no cambian nada."""
    base_course = r.candidate_courses()[(ds.C0.name, "asthma_24f")]["paco2"]
    for witness in ("LOW", "CENTER_REFERENCE"):
        row = r.exhaustion_courses()[(ds.C0.name, "asthma_24f", witness, ex.BOUNDED_FRACTION)]
        assert row["paco2"] == base_course, (witness, row["paco2"], base_course)
    with_drive = r.exhaustion_courses()[(ds.C1.name, "asthma_24f", "CENTER_REFERENCE", ex.BOUNDED_FRACTION)]
    assert with_drive["paco2"][1] > r.candidate_courses()[(ds.C1.name, "asthma_24f")]["paco2"][1] + 3.0


def test_g8_la_compensacion_se_consume_y_el_fracaso_empieza_sin_elegir_ningun_corte():
    rows = r.compensation_to_failure()
    compensated = rows[(ds.C1.name, "asthma_24f", "CENTER_REFERENCE")]
    assert compensated["compensating_at_arrival"] is True
    assert compensated["margin_is_consumed"] is True
    assert compensated["margin_reaches_zero"] is False, "el margen se consume y NO llega a cero: eso es el hallazgo"
    assert compensated["first_rising_minute"] == 1
    severe = rows[(ds.C0.name, "asthma_49m", "ninguno")]
    assert severe["compensating_at_arrival"] is False, "el severo llega ya sin margen que dar"


def test_g8b_el_candidato_de_distress_le_devuelve_al_caso_severo_su_compensacion():
    """Efecto que no se buscaba: sin distress el asma severa llega con margen 0,0000 exacto; con C1, con 0,3660."""
    rows = r.compensation_to_failure()
    without = rows[(ds.C0.name, "asthma_49m", "ninguno")]
    with_drive = rows[(ds.C1.name, "asthma_49m", "ninguno")]
    assert without["margin_span"] == (0.0, 0.0)
    assert with_drive["margin_span"][0] == 0.366
    assert with_drive["compensating_at_arrival"] is True
    exhausted = rows[(ds.C1.name, "asthma_49m", "CENTER_REFERENCE")]
    assert exhausted["margin_is_consumed"] is True
    assert exhausted["margin_span"] == (0.366, 0.2772)


def test_g9_el_escritor_del_agotamiento_NO_esta_registrado_y_eso_es_una_barrera():
    import clinical_core.integration as integration
    assert integration._REGISTRY.get(ex.RespiratoryExhaustion.type_name) is None
    assert "NO está registrado" in ex.RespiratoryExhaustion.__doc__


def test_g10_el_agotamiento_escribe_la_mecanica_con_su_PROPIA_procedencia():
    """Comparte coordenada con la obstrucción y no comparte fuente: la procedencia queda separable."""
    import clinical_core.integration as integration
    anchors, profile, writers = P.base("asthma_49m")
    moved, tuned = ds.apply(ds.C1, anchors, profile, P.arrival_acid_drive("asthma_49m"))
    exhaustion = ex.writer("CENTER_REFERENCE", P.arrival_load("asthma_49m", ds.C1))
    result = integration.run(moved, list(writers) + [exhaustion], 5, tuned)
    sources = {change.source.key for record in result.records for change in record.mechanics}
    assert len(sources) == 2, sources
    assert any("exhaustion" in key for key in sources) and any("obstruction" in key for key in sources), sources


def test_g11_lo_que_el_agotamiento_NO_implementa_queda_declarado():
    assert len(ex.NOT_IMPLEMENTED) >= 4
    assert any("central_availability" in text for text in ex.NOT_IMPLEMENTED)
    assert any("recuperación" in text for text in ex.NOT_IMPLEMENTED)
    kinds = {kind for kind, _text in ex.BASIS}
    assert kinds == {ex.EVIDENCE, ex.INFERENCE, ex.MODELLING}, kinds


# ------------------------------------------------------------------ G. el alcance, dicho

def test_h1_nada_de_esto_toca_el_nucleo_ni_amplia_ninguna_autoridad():
    import runtime_shadow
    assert runtime_shadow.COMMON_CORE_RUNTIME_AUTHORITY is False
    anchors, profile, _writers = P.base("asthma_49m")
    assert profile.distress_to_respiratory_drive_gain is None
    assert profile.distress_to_sympathetic_gain is None
    assert anchors.arrival_respiratory_distress == 0.0
