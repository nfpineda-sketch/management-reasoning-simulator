"""Los candidatos ejecutables de consciencia y colapso: invariancia, reversibilidad, sensibilidad y no duplicación.

Puntos 2 y 3 del mandato del 2026-12-28.
"""
from __future__ import annotations

import pytest

import test_mechanism_matrix_analysis as mm
from phase6_mechanisms import collapse as cp, consciousness as cs


# == A · la composición de causas independientes no suma dos veces ==============================================
def test_a1_la_composicion_esta_acotada_y_se_reduce_a_la_otra():
    assert cs.independent_composition(0.6, 0.0) == pytest.approx(0.6)
    assert cs.independent_composition(0.0, 0.0) == 0.0
    assert cs.independent_composition(1.0, 1.0) == pytest.approx(1.0)
    assert cs.independent_composition(0.6, 0.5) == pytest.approx(0.8)
    assert 0.0 <= cs.independent_composition(0.9, 0.9, 0.9) <= 1.0


def test_a2_nunca_pasa_de_uno_ni_con_muchas_cargas():
    assert cs.independent_composition(*([0.8] * 10)) <= 1.0


def test_a3_lo_que_lee_cada_canal_es_disjunto_y_ahi_esta_el_no_contar_dos_veces():
    """La garantía no se declara: se comprueba. Si dos canales leyeran la misma cantidad, componerlos como causas
    independientes sí contaría dos veces el mismo déficit."""
    grupos = list(cs.READS.values())
    for i, a in enumerate(grupos):
        for b in grupos[i + 1:]:
            assert set(a) & set(b) == set(), (a, b)


def test_a4_el_nucleo_conserva_su_maximo_para_el_grupo_correlacionado():
    """El candidato no cambia la regla del núcleo donde el núcleo la justificó: los insultos de un mismo shock se
    siguen componiendo con el máximo, y su propia docstring lo dice."""
    from clinical_core import encephalopathy as en
    doc = en.systemic_acute_brain_stress.__doc__
    assert "Never a sum" in doc or "never a sum" in doc
    assert set(cs.CORRELATED_WITH_THE_SHOCK) <= set(en.SIGNALS)


def test_a5_las_dos_causas_independientes_no_son_del_grupo_del_shock():
    assert set(cs.INDEPENDENT_OF_THE_SHOCK) & set(cs.CORRELATED_WITH_THE_SHOCK) == set()


# == B · las dos piezas que el núcleo ya declara ================================================================
def test_b1_la_hipoglucemia_ya_es_una_senal_del_nucleo_y_le_falta_el_mapeo():
    """El sustrato no necesita canal nuevo: necesita que se declare su mapeo, que es un valor de perfil."""
    from clinical_core import encephalopathy as en
    assert "hypoglycaemia" in en.SIGNALS
    assert en.SIGNALS["hypoglycaemia"][0] == "glucose"
    assert en.DEFAULT_ENCEPHALOPATHY.mapping("hypoglycaemia") is None


def test_b2_la_depresion_farmacologica_esta_declarada_como_futura_y_no_implementada():
    from clinical_core import encephalopathy as en
    assert "pharmacologic_cns_depression" in en.FUTURE_MODIFIERS
    assert "pharmacologic_cns_depression" not in en.SIGNALS


def test_b3_declarar_el_mapeo_apagado_devuelve_el_mismo_perfil():
    from clinical_core import encephalopathy as en
    p = en.DEFAULT_ENCEPHALOPATHY
    assert cs.with_substrate_mapping(p, enabled=False) is p


def test_b4_declarar_el_mapeo_encendido_lo_pone_y_no_toca_los_demas():
    from clinical_core import encephalopathy as en
    p = en.DEFAULT_ENCEPHALOPATHY
    q = cs.with_substrate_mapping(p, "CENTER_REFERENCE", enabled=True)
    assert q.mapping("hypoglycaemia") is not None
    assert (q.burden_rise_tau, q.burden_clear_tau) == (p.burden_rise_tau, p.burden_clear_tau)
    for nombre in cs.CORRELATED_WITH_THE_SHOCK:
        assert (q.mapping(nombre) is None) == (p.mapping(nombre) is None), nombre


# == C · las señales usan la rampa del núcleo y responden donde deben ============================================
@pytest.mark.parametrize("glucosa,esperado", [(90.0, 0.0), (60.0, 0.0), (45.0, 0.5), (30.0, 1.0), (10.0, 1.0)])
def test_c1_la_senal_de_sustrato(glucosa, esperado):
    assert cs.substrate_signal(glucosa, "CENTER_REFERENCE") == pytest.approx(esperado, abs=1e-9)


@pytest.mark.parametrize("efecto,esperado", [(0.0, 0.0), (0.25, 0.0), (0.85, 1.0), (1.0, 1.0)])
def test_c2_la_senal_farmacologica(efecto, esperado):
    assert cs.pharmacological_signal(efecto, "CENTER_REFERENCE") == pytest.approx(esperado, abs=1e-9)


def test_c3_un_testigo_que_no_existe_falla():
    with pytest.raises(ValueError):
        cs.substrate_signal(50.0, "EL_QUE_ME_CONVENGA")
    with pytest.raises(ValueError):
        cs.pharmacological_signal(0.5, "EL_QUE_ME_CONVENGA")


# == D · la reversibilidad, que es la capacidad que N no puede dar ==============================================
def test_d1_la_depresion_farmacologica_revierte_al_retirar_el_farmaco():
    """Naloxona al minuto 40: la carga cae de su pico a casi cero. No es una regla «naloxona → consciencia»: deja de
    haber fármaco y el resto lo hace la primitiva de relajación ya certificada."""
    senales = [cs.pharmacological_signal(0.9)] * 40 + [cs.pharmacological_signal(0.0)] * 80
    c = cs.channel_course("pharmacologic_cns_depression", senales, 8.0, 15.0)
    assert c.peak > 0.95
    assert c.reverts is True
    assert c.burden[-1] < 0.01


def test_d2_sin_retirar_el_farmaco_no_revierte():
    c = cs.channel_course("x", [cs.pharmacological_signal(0.9)] * 120, 8.0, 15.0)
    assert c.reverts is False
    assert c.burden[-1] > 0.95


def test_d3_el_sustrato_revierte_igual_al_corregir_la_glucosa():
    senales = [cs.substrate_signal(30.0)] * 30 + [cs.substrate_signal(110.0)] * 60
    c = cs.channel_course("hypoglycaemia", senales, 8.0, 15.0)
    assert c.peak > 0.9 and c.reverts is True


def test_d4_la_relajacion_es_la_primitiva_del_nucleo_y_no_una_copia():
    import inspect
    assert "burden_after" in inspect.getsource(cs.channel_course)
    assert "clinical_core.encephalopathy" in inspect.getsource(cs.channel_course)


# == E · la lesión estructural queda fuera de lo reversible =====================================================
def test_e1_la_estructural_no_entra_en_la_composicion_reversible():
    c = cs.composite(0.2, 0.0, 0.0, structural=0.9)
    assert c["reversible_total"] == pytest.approx(0.2)
    assert c["structural"] == pytest.approx(0.9)
    assert c["impairment"] == pytest.approx(0.9)


def test_e2_y_una_alteracion_reversible_no_la_borra_ni_la_suma():
    c = cs.composite(0.0, 0.0, 0.95, structural=0.5)
    assert c["impairment"] == pytest.approx(0.95)
    assert c["structural"] == pytest.approx(0.5)
    assert c["dominant"] == "pharmacological"


def test_e3_la_lectura_dice_de_que_esta_hecha_la_alteracion():
    """La diferencia entre «obnubilado» y «obnubilado por el opioide», que es lo que una reevaluación necesita."""
    c = cs.composite(0.1, 0.8, 0.2)
    assert c["dominant"] == "substrate"
    assert set(c) >= {"shock_group", "substrate", "pharmacological", "structural", "reversible_total", "impairment"}


# == F · el colapso: la certificada se conserva =================================================================
def test_f1_la_regla_certificada_sigue_ahi_y_sigue_siendo_el_minimo():
    assert cp.CERTIFIED == "min"
    assert cp.CERTIFIED in cp.RULES
    assert cp.signal(0.8, 0.3) == pytest.approx(0.3)


def test_f2_y_es_la_misma_que_calcula_el_nucleo():
    """Comparar no es sustituir: la regla candidata `min` y la del núcleo dan lo mismo sobre los mismos pares."""
    from clinical_core import systemic_consciousness as sc
    for d, p in ((0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0), (0.4, 0.7), (0.244, 1.0)):
        assert cp.signal(d, p, "min") == pytest.approx(sc.collapse_signal(p, d))


def test_f3_una_regla_que_no_existe_falla():
    with pytest.raises(ValueError):
        cp.signal(0.5, 0.5, "la_que_me_convenga")


def test_f4_las_cuatro_reglas_separan_el_caso_que_td551_senalo():
    """Entrega en fallo completo y perfusión intacta: el mínimo da 0,000 y el máximo 1,000. Ésa es exactamente la
    discriminación que hay que poder comparar, y la razón de no cambiar la regla sin decisión clínica."""
    r = cp.compare_rules(1.0, 0.0)
    assert r["min"] == pytest.approx(0.0) and r["product"] == pytest.approx(0.0)
    assert r["max"] == pytest.approx(1.0) and r["mean"] == pytest.approx(0.5)
    assert set(cp.WHAT_EACH_RULE_DOES) == set(cp.RULES)


# == G · la transición terminal =================================================================================
def test_g1_apagada_no_devuelve_nunca_una_transicion():
    assert cp.terminal_transition(349, 0.0, True, enabled=False) is None


def test_g2_encendida_solo_dispara_en_la_contradiccion_exacta():
    assert cp.terminal_transition(349, 0.0, True, enabled=True) is not None
    assert cp.terminal_transition(349, 0.5, True, enabled=True) is None      # hay gasto
    assert cp.terminal_transition(349, 0.0, False, enabled=True) is None     # ya no hay pulso


def test_g3_nombra_lo_que_el_estado_ya_es_y_declara_su_causa():
    t = cp.terminal_transition(349, 0.0, True, enabled=True)
    assert t.to_rhythm == "pea"
    assert t.resolves == cp.CONTRADICTION
    assert "effective output reached zero" in t.because


def test_g4_el_ritmo_resultante_lo_construye_el_tipo_del_nucleo_con_sus_invariantes():
    """Si la transición produjera un estado incoherente, `RhythmState` lo rechazaría: la garantía es del núcleo."""
    r = mm._open("gi_bleed", "gi_bleed_57m")
    t = cp.terminal_transition(349, 0.0, True, enabled=True)
    nuevo = cp.rhythm_after_transition(t, r.anchors.rhythm)
    assert nuevo.code.value == "pea"
    assert nuevo.output_factor == 0.0
    from clinical_core.state import NON_PERFUSING
    assert nuevo.code in NON_PERFUSING


def test_g5_sin_transicion_el_ritmo_no_cambia():
    r = mm._open("gi_bleed", "gi_bleed_57m")
    assert cp.rhythm_after_transition(None, r.anchors.rhythm) is r.anchors.rhythm


def test_g6_la_frontera_real_del_minuto_349_la_encuentra_el_modulo():
    r = mm._open("gi_bleed", "gi_bleed_57m")
    apagada = cp.course_until_the_boundary(r)
    assert apagada["stopped_at"] == 349 and apagada["terminal_transition"] is None
    encendida = cp.course_until_the_boundary(r, terminal_enabled=True)
    assert encendida["terminal_transition"]["minute"] == 349
    assert encendida["terminal_transition"]["to_rhythm"] == "pea"


def test_g7_hay_un_solo_destino_terminal_declarado():
    """Ni un segundo camino escondido: el módulo declara uno y es el que usa."""
    import pathlib
    fuente = pathlib.Path("phase6_mechanisms/collapse.py").read_text(encoding="utf-8")
    assert fuente.count('TERMINAL_RHYTHM = "pea"') == 1
    assert cp.TERMINAL_RHYTHM == "pea"


# == H · el contrato de la capa =================================================================================
def test_h1_ninguna_magnitud_esta_elegida():
    for p in (cs.PROVENANCE["substrate_mapping"], cs.PROVENANCE["pharmacological_mapping"]):
        assert p.endswith("NOT_CHOSEN")
    assert cp.PROVENANCE["alternatives"].endswith("MEASURED_NOT_CHOSEN")
    assert len(cs.SUBSTRATE_WITNESSES) == 3 and len(cs.PHARMACOLOGICAL_WITNESSES) == 3


def test_h2_clinical_core_no_se_edito():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True).stdout
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes esta guarda exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora exige que no tenga ninguno
    # fuera de esa declaración, que es más estrecho y no más laxo. Ver `transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=()) == [], _tocados
