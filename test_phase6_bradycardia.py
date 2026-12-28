"""Los mecanismos candidatos de la bradicardia: potasio, conducción, ritmo y la reserva integrada.

Punto 4 del mandato del 2026-12-28. Prueba **código que corre**, no una lectura del punto de partida: eso ya está en
`test_bradycardia_line.py` (`TD-552`).
"""
from __future__ import annotations

import pytest

from phase6_mechanisms import bradycardia as br

TESTIGOS = tuple(br.POTASSIUM_WITNESSES)


# == A · el potasio tiene dos lados =============================================================================
def test_a1_el_potasio_normal_no_da_senal_por_ningun_lado():
    s = br.potassium_signals(4.0)
    assert s["hyperkalaemia"] == 0.0 and s["hypokalaemia"] == 0.0


def test_a2_la_hipokalemia_no_entra_por_el_lado_de_la_hiperkalemia():
    """Un mecanismo de un solo lado habría estado mal y habría parecido bien: a K 2,0 el lado alto vale 0."""
    s = br.potassium_signals(2.0)
    assert s["hypokalaemia"] == pytest.approx(1.0)
    assert s["hyperkalaemia"] == 0.0


def test_a3_la_hiperkalemia_satura_y_la_hipokalemia_tambien():
    assert br.potassium_signals(8.5)["hyperkalaemia"] == pytest.approx(1.0)
    assert br.potassium_signals(12.0)["hyperkalaemia"] == pytest.approx(1.0)
    assert br.potassium_signals(1.0)["hypokalaemia"] == pytest.approx(1.0)


def test_a4_solo_el_lado_alto_alimenta_la_conduccion():
    """La hipokalemia aumenta la excitabilidad; no enlentece la conducción. Medido: a K 2,0 el deterioro es 0."""
    assert br.conduction_impairment(2.0) == 0.0
    assert br.conduction_impairment(8.0) > 0.9


@pytest.mark.parametrize("witness", TESTIGOS)
def test_a5_un_testigo_valido_siempre_responde_y_uno_invalido_falla(witness):
    assert set(br.potassium_signals(6.0, witness)) == {"hyperkalaemia", "hypokalaemia"}
    with pytest.raises(ValueError):
        br.potassium_signals(6.0, "EL_QUE_ME_CONVENGA")


# == B · la conducción, y que el fármaco entra por ahí también ===================================================
def test_b1_el_deterioro_es_monotono_en_el_potasio():
    valores = [br.conduction_impairment(k) for k in (4.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 9.0)]
    assert valores == sorted(valores), valores


def test_b2_el_estado_es_monotono_en_el_deterioro():
    indices = [br.CONDUCTION_STATES.index(br.conduction_state(d)) for d in (0.0, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0)]
    assert indices == sorted(indices), indices


def test_b3_el_betabloqueo_solo_ya_deteriora_la_conduccion():
    """Con el potasio normal, un betabloqueo marcado lleva la conducción a alto grado: el fármaco actúa sobre la
    conducción, no sobre la frecuencia, que es el orden que el módulo declara."""
    assert br.conduction_state(br.conduction_impairment(4.0, 0.0)) == "intact"
    assert br.conduction_state(br.conduction_impairment(4.0, 0.8)) == "high_grade"


def test_b4_las_dos_causas_no_se_suman_dos_veces():
    """Reutiliza la **misma** composición de causas independientes del módulo de consciencia, no una segunda."""
    import inspect
    fuente = inspect.getsource(br.conduction_impairment)
    assert "independent_composition" in fuente
    assert br.conduction_impairment(8.5, 1.0) <= 1.0
    # una sola causa basta para llegar al bloqueo; añadir la otra no lo supera
    assert br.conduction_impairment(8.5, 0.0) == pytest.approx(br.conduction_impairment(8.5, 1.0))


# == C · la frecuencia: el escape no es una fracción =============================================================
def test_c1_en_el_bloqueo_completo_la_frecuencia_es_el_escape_y_no_escala():
    """Tratarlo como fracción habría dado un bloqueo completo **más rápido** en un paciente taquicárdico."""
    for sinusal in (50.0, 75.0, 130.0):
        assert br.sustained_rate_bpm(sinusal, "complete_block") == pytest.approx(
            br.CONDUCTION_WITNESSES["CENTER_REFERENCE"]["escape_bpm"])


def test_c2_fuera_del_bloqueo_la_frecuencia_si_escala_con_la_sinusal():
    assert br.sustained_rate_bpm(100.0, "slowed") > br.sustained_rate_bpm(50.0, "slowed")
    assert br.sustained_rate_bpm(75.0, "intact") == pytest.approx(75.0)


def test_c3_propiedad_medida_y_declarada_el_alto_grado_puede_ser_mas_lento_que_el_escape():
    """No se calla: con la frecuencia sinusal de 75 y el testigo central, el alto grado sostiene 37,5 y el escape del
    bloqueo completo es 38,0, así que la frecuencia **no** es monótona en el estado. Es defendible —un bloqueo de alto
    grado con conducción lenta puede ir por debajo de un escape de la unión— y queda como propiedad medida, abierta a
    lectura clínica, no como una monotonía que el módulo prometa."""
    alto = br.sustained_rate_bpm(75.0, "high_grade")
    escape = br.sustained_rate_bpm(75.0, "complete_block")
    assert alto < escape, (alto, escape)
    # y con una sinusal más alta el orden se invierte, que es justo lo que lo hace una propiedad y no un defecto
    assert br.sustained_rate_bpm(110.0, "high_grade") > escape


# == D · la reserva se integra, no se duplica ===================================================================
def test_d1_llama_a_la_funcion_certificada_de_la_enmienda_4():
    import inspect
    fuente = inspect.getsource(br.available_reserve_bpm)
    assert "chronotropic_reserve" in fuente and "reserve_bpm" in fuente
    assert br.PROVENANCE["chronotropic_reserve"].endswith("CALLED_NOT_REIMPLEMENTED")


def test_d2_la_pieza_nueva_es_si_el_paciente_puede_usarla():
    """La reserva existe o no —eso ya lo decía el núcleo—; lo que no decía nadie es si está **disponible**."""
    assert br.available_reserve_bpm(75.0, 160.0, None, "intact") == pytest.approx(85.0)
    assert br.available_reserve_bpm(75.0, 160.0, None, "complete_block") == 0.0
    assert 0.0 < br.available_reserve_bpm(75.0, 160.0, None, "intact", 0.8) < 85.0


def test_d3_una_reserva_declarada_por_el_caso_manda_sobre_el_techo_de_la_familia():
    """La Enmienda 4 ya resuelve esta precedencia y el candidato no la reinventa."""
    assert br.available_reserve_bpm(75.0, 160.0, 40.0, "intact") == pytest.approx(40.0)


def test_d4_el_bloqueo_completo_anula_la_reserva_por_grande_que_sea():
    assert br.available_reserve_bpm(40.0, 200.0, None, "complete_block") == 0.0
    assert br.available_reserve_bpm(40.0, 200.0, 150.0, "complete_block") == 0.0


# == E · la transición de ritmo, reversible por construcción ====================================================
def test_e1_apagada_no_devuelve_nunca_una_transicion():
    assert br.rhythm_transition(10, "sinus", "complete_block", enabled=False) is None


def test_e2_encendida_transita_solo_cuando_el_destino_cambia():
    assert br.rhythm_transition(10, "sinus", "slowed", enabled=True) is None       # sigue siendo sinusal
    t = br.rhythm_transition(10, "sinus", "complete_block", enabled=True)
    assert t is not None and t.to_rhythm == "complete_av_block"
    assert t.conduction_state == "complete_block"


def test_e3_la_vuelta_sale_de_la_misma_funcion_y_por_eso_es_simetrica():
    """Sin un camino de retorno aparte que pudiera no ser simétrico: si la conducción mejora, la misma llamada da la
    transición de vuelta."""
    vuelta = br.rhythm_transition(50, "complete_av_block", "intact", enabled=True)
    assert vuelta is not None and vuelta.to_rhythm == "sinus"


def test_e4_el_ritmo_resultante_lo_construye_el_tipo_del_nucleo():
    from clinical_core.state import RhythmCode, RhythmState
    actual = RhythmState(RhythmCode.SINUS, 75.0, 1.0, True)
    t = br.rhythm_transition(10, "sinus", "complete_block", enabled=True)
    nuevo = br.rhythm_after(t, actual, 75.0)
    assert nuevo.code is RhythmCode.COMPLETE_AV_BLOCK
    assert nuevo.rate_bpm == pytest.approx(38.0)
    assert nuevo.pulse_present is True


def test_e5_el_marcapasos_no_lo_pone_la_conduccion():
    """`paced` existe en el vocabulario y **no** está en el mapa de estados: lo pone una intervención, no un estado
    fisiológico. Confundirlos habría hecho que un bloqueo se «marcapase» solo."""
    assert "paced" not in br.RHYTHM_OF_STATE.values()
    assert set(br.RHYTHM_OF_STATE) == set(br.CONDUCTION_STATES)


# == F · el curso completo, encendido y apagado =================================================================
def test_f1_apagado_el_curso_no_cambia_nada():
    serie = [4.0] * 20 + [8.5] * 40
    c = br.course(serie, enabled=False)
    assert set(c["state"]) == {"intact"}
    assert set(c["rate_bpm"]) == {75.0}
    assert c["transitions"] == () and c["final_rhythm"] == "sinus"
    assert c["witness"] is None


def test_f2_encendido_una_hiperkalemia_progresiva_lleva_al_bloqueo_y_vuelve():
    """El curso que el mandato pide poder representar: sube el potasio, la conducción se deteriora, el ritmo
    transita, y al corregirlo vuelve. Dos transiciones, no una."""
    serie = [4.0] * 10 + [8.5] * 30 + [4.0] * 30
    c = br.course(serie, enabled=True)
    assert c["state"][0] == "intact"
    assert "complete_block" in c["state"]
    assert c["final_rhythm"] == "sinus"
    assert len(c["transitions"]) == 2, c["transitions"]
    assert c["transitions"][0]["to_rhythm"] == "complete_av_block"
    assert c["transitions"][1]["to_rhythm"] == "sinus"


def test_f3_la_frecuencia_cae_y_se_recupera_con_el_estado():
    serie = [4.0] * 10 + [8.5] * 30 + [4.0] * 30
    c = br.course(serie, enabled=True)
    assert min(c["rate_bpm"]) < 50.0
    assert c["rate_bpm"][0] == pytest.approx(75.0) and c["rate_bpm"][-1] == pytest.approx(75.0)


@pytest.mark.parametrize("witness", TESTIGOS)
def test_f4_sensibilidad_los_tres_testigos_llegan_al_bloqueo_en_momentos_distintos(witness):
    serie = [4.0 + i * 0.1 for i in range(60)]
    c = br.course(serie, witness=witness, enabled=True)
    assert "complete_block" in c["state"], witness
    primero = c["state"].index("complete_block")
    assert 0 < primero < len(serie), (witness, primero)


def test_f5_el_orden_de_los_tres_testigos_se_conserva():
    """Invariancia de orden: el testigo más permisivo llega al bloqueo más tarde, en los tres."""
    serie = [4.0 + i * 0.1 for i in range(60)]
    momentos = [br.course(serie, witness=w, enabled=True)["state"].index("complete_block")
                for w in ("LOW", "CENTER_REFERENCE", "HIGH")]
    assert momentos[0] <= momentos[1] <= momentos[2], momentos


# == G · el contrato de la capa =================================================================================
def test_g1_no_es_un_motor_de_la_bradicardia():
    """Nada de este módulo sabe qué familia lo usa: el mandato prohíbe motores por enfermedad."""
    import pathlib
    fuente = pathlib.Path("phase6_mechanisms/bradycardia.py").read_text(encoding="utf-8")
    cuerpo = fuente.split('"""', 2)[2]
    for nombre in ("gi_bleed", "bradycardia_", "family_engine", "clinical_cases"):
        assert nombre not in cuerpo, nombre


def test_g2_ninguna_magnitud_esta_elegida():
    for clave in ("potassium_mapping", "conduction_fractions", "conduction_cuts"):
        assert br.PROVENANCE[clave].endswith("NOT_CHOSEN")
    assert len(br.POTASSIUM_WITNESSES) == 3 == len(br.CONDUCTION_WITNESSES) == len(br.CONDUCTION_CUTS)


def test_g3_clinical_core_solo_lo_que_la_etapa_activa_declara():
    """Ver `test_phase6_transition_analysis.undeclared_edits` (FD-A6-08).

    Esta guarda decía «`clinical_core/` no se editó», y era cierto mientras ninguna línea abriera una enmienda. Abrirla
    SÍ lo edita, por el único camino que el linaje admite: una etapa que declara sus propios archivos y las inserciones
    que hizo en los comunes, de modo que su predecesora se reconstruye byte a byte. Lo que se hace es ESTRECHARLA —puede
    tocarse exactamente lo que la etapa activa declara y nada más—, así que un archivo del núcleo editado fuera de esa
    declaración la sigue poniendo roja. Se lee `git status --short`, que ve también los archivos nuevos.
    """
    import subprocess

    import test_phase6_transition_analysis as tr
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"], capture_output=True, text=True).stdout
    tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert tr.undeclared_edits(tocados, forbidden=()) == [], tocados
    assert "clinical_core/membrane_excitability.py" not in tocados, "la membrana no entró al núcleo"
