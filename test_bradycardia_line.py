"""La línea experimental de bradicardia: el punto de partida, medido sobre el núcleo real.

Punto 4 del mandato del 2026-12-28. Ninguna prueba de aquí escribe fisiología, declara una familia ni enciende nada:
miden qué hay antes de proponer, porque el mandato también dice «no construyas motores independientes por enfermedad»
y para saber qué mecanismo común falta hay que medir primero cuál existe.
"""
from __future__ import annotations

import pytest

import test_bradycardia_line_analysis as br
import test_mechanism_matrix_analysis as mm


# == A · los estados del ritmo: el vocabulario está, nadie lo conduce ============================================
def test_a1_el_nucleo_ya_nombra_los_dos_ritmos_de_bradicardia():
    c = br.codigos_de_ritmo()
    assert "complete_av_block" in c["todos"] and "paced" in c["todos"]
    assert c["de_bradicardia"] == ("complete_av_block", "paced")


def test_a2_las_seis_familias_migradas_llegan_todas_en_sinusal():
    """El vocabulario existe y ninguna familia lo usa: no es que falte el nombre, falta quien lo conduzca."""
    llegada = br.ritmo_de_llegada_de_las_familias()
    assert len(llegada) == 10
    assert set(llegada.values()) == {"sinus"}, llegada


def test_a3_el_codigo_del_ritmo_no_cambia_en_ninguna_corrida():
    """Medido por conducta y no por `grep`: varios módulos del núcleo construyen un `RhythmState` cada minuto para
    llevar la frecuencia adelante, y eso no es conducir el ritmo. El **código** no llega a ser otro en ninguna de las
    corridas migradas; el único camino que lo cambiaría es el terminal del colapso, que está apagado."""
    import test_physiology_decisions_analysis as pd
    for fam, case in pd._runs():
        v = br.el_codigo_de_ritmo_cambia_alguna_vez(mm._open(fam, case))
        assert v is not None, case
        assert v["cambia"] is False, (case, v)
        assert v["codigos_vistos"] == ("sinus",), (case, v)


def test_a4_el_ritmo_no_exige_enmienda_porque_ya_esta_escrito():
    assert br.PUNTO_DE_PARTIDA[br.RITMO]["exige_enmienda"] is False
    assert br.PUNTO_DE_PARTIDA[br.RITMO]["existe"] == "vocabulario"


# == B · el potasio: transportado, nunca leído ==================================================================
@pytest.mark.parametrize("case", ["gi_bleed_57m", "acs_70f_left_main"])
def test_b1_cambiar_el_potasio_no_cambia_nada_de_la_trayectoria(case):
    """De hipokalemia grave (2,0) a hiperkalemia letal (9,0), la trayectoria es **idéntica**. No se concluye de un
    grep: se concluye de que la fisiología no se entera."""
    fam = "gi_bleed" if case.startswith("gi") else "acs"
    r = mm._open(fam, case)
    resultado = br.el_potasio_mueve_algo(r)
    assert set(resultado) == set(br.BARRIDO_DE_POTASIO)
    assert all(resultado.values()), {k: v for k, v in resultado.items() if not v}


def test_b2_y_sin_embargo_el_potasio_se_transporta_a_tres_sitios():
    """Está en las capas de llegada, en el estado y en la tabla de comparación. Es un dato que viaja sin leerse."""
    import pathlib
    derived = pathlib.Path("clinical_core/derived.py").read_text(encoding="utf-8")
    state = pathlib.Path("clinical_core/state.py").read_text(encoding="utf-8")
    comparison = pathlib.Path("clinical_core/comparison.py").read_text(encoding="utf-8")
    assert "anchors.k" in derived and "k=anchors.k" in state and "c.k" in comparison


def test_b3_por_eso_el_potasio_exige_enmienda():
    assert br.PUNTO_DE_PARTIDA[br.POTASIO]["exige_enmienda"] is True
    assert br.PUNTO_DE_PARTIDA[br.POTASIO]["lo_conduce"] is None


# == C · la conducción no existe ================================================================================
def test_c1_la_conduccion_no_aparece_ni_una_vez_en_el_nucleo():
    assert br.conduccion_en_el_nucleo() == 0


def test_c2_y_por_eso_exige_enmienda():
    assert br.PUNTO_DE_PARTIDA[br.CONDUCCION]["existe"] is False
    assert br.PUNTO_DE_PARTIDA[br.CONDUCCION]["exige_enmienda"] is True


# == D · la reserva cronotrópica existe y nadie la declara ======================================================
def test_d1_la_reserva_existe_como_enmienda_4():
    from clinical_core import amendment_4 as a4
    assert "chronotropic_reserve.py" in " ".join(a4.OWN)


def test_d2_pero_ningun_caso_migrado_la_declara():
    """Existe y está apagada: `None` en los diez casos. La bradicardia bajo betabloqueo es justo el cuadro que la
    necesitaría, y es una familia que todavía no tiene adaptador (`TD-549`)."""
    reserva = br.reserva_cronotropica_de_las_familias()
    assert len(reserva) == 10
    assert set(reserva.values()) == {None}, {k: v for k, v in reserva.items() if v is not None}


def test_d3_la_reserva_no_exige_enmienda_nueva():
    assert br.PUNTO_DE_PARTIDA[br.CRONOTROPICA]["exige_enmienda"] is False


# == E · la lectura de la línea ==================================================================================
def test_e1_de_las_cuatro_piezas_dos_existen_y_dos_exigen_enmienda():
    exigen = {k for k, v in br.PUNTO_DE_PARTIDA.items() if v["exige_enmienda"]}
    assert exigen == {br.POTASIO, br.CONDUCCION}
    no_exigen = set(br.PUNTO_DE_PARTIDA) - exigen
    assert no_exigen == {br.RITMO, br.CRONOTROPICA}


def test_e2_la_linea_no_propone_ningun_mecanismo_todavia():
    assert br.ESTADO == "LINE_OPENED_STARTING_POINT_MEASURED_NO_MECHANISM_PROPOSED"


def test_e3_clinical_core_no_se_edito():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"], capture_output=True, text=True).stdout
    assert salida.strip() == "", salida
