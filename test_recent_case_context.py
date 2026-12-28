"""El contexto de turno simulado: dónde es pertinente, y la separación entre lo entregado y su uso.

Punto 2f del mandato del 2026-12-28. SÓLO LECTURA: no declara oportunidades, no crea casos, no juzga.
"""
from __future__ import annotations

import pytest

import cognitive_catalog as cc
import encounter_framing as ef
import test_recent_case_context_analysis as rc


# -- A · la unidad correcta es el desafío ------------------------------------------------------------------------

def test_a1_el_elemento_se_indexa_por_desafio_y_no_por_caso():
    """La corrección: `recent_case_context_of` toma un `challenge_id`. Un conteo por caso mide otra cosa."""
    import inspect
    firma = inspect.signature(ef.recent_case_context_of)
    assert list(firma.parameters) == ["challenge_id"]
    # y el otro elemento del encuadre sí se indexa por caso: son dos ejes distintos, no un descuido
    assert list(inspect.signature(ef.handover_impression_of).parameters) == ["case_id"]


def test_a2_un_desafio_de_ocho_lo_ofrece():
    ofrecen = rc.offering_challenges()
    assert sorted(ofrecen) == ["R2-03"], sorted(ofrecen)
    assert len(cc.BIAS_CHALLENGES) == 8
    assert "respiratory infection" in ofrecen["R2-03"]


def test_a3_el_texto_sale_del_catalogo_y_no_esta_escrito_en_la_capa_de_medicion():
    """Una segunda copia de la frase sería una segunda fuente que se desincroniza."""
    from pathlib import Path
    fuente = (Path(__file__).parent / "test_recent_case_context_analysis.py").read_text(encoding="utf-8")
    texto = rc.offering_challenges()["R2-03"]
    assert texto not in fuente
    assert texto == (cc.BIAS_CONTEXTS["availability"] or {})["prime_text"].strip()


# -- B · las dos parejas de R2-03 son dos cosas opuestas ------------------------------------------------------------

def test_b1_r2_03_apunta_a_dos_familias_y_el_contexto_las_separa():
    filas = rc.pairings()
    assert len(filas) == 2, filas
    por_familia = {f["family"]: f for f in filas}
    assert sorted(por_familia) == ["pneumonia", "pulmonary_embolism"]
    assert por_familia["pneumonia"]["direction"] == rc.CONSONANT
    assert por_familia["pulmonary_embolism"]["direction"] == rc.DISCORDANT


def test_b2_solo_la_embolia_es_curricularmente_pertinente():
    """Con una neumonía, seguir el contexto ACIERTA: la pareja no distingue a quien compara de quien no."""
    pertinentes = rc.pertinent_pairings()
    assert [(f["challenge_id"], f["family"]) for f in pertinentes] == [("R2-03", "pulmonary_embolism")]
    assert len(pertinentes) == 1 and len(rc.pairings()) == 2


def test_b3_las_dos_direcciones_no_son_grados_de_una_escala():
    """No se suman ni se promedian: son dos cosas distintas. Comprobado en el tipo, no sólo en la prosa."""
    for f in rc.pairings():
        assert f["direction"] in (rc.CONSONANT, rc.DISCORDANT)
        assert isinstance(f["pertinent"], bool)
        assert f["why"]


def test_b4_la_pareja_pertinente_tiene_pacientes_reales_en_el_banco():
    """Lo que hace que NO haga falta una variante sintética: el paciente discordante ya existe."""
    fila = rc.pertinent_pairings()[0]
    assert fila["variants"] == ("pulmonary_embolism_33f", "pulmonary_embolism_61m")
    import clinical_cases as clc
    disponibles = {v["id"] for v in clc.FAMILIES["pulmonary_embolism"]["variants"]}
    assert set(fila["variants"]) == disponibles


def test_b5_no_hay_hueco_que_una_variante_sintetica_deba_llenar():
    """El mandato AUTORIZA crear variantes donde el contexto sea pertinente; medido, no hace falta ninguna."""
    assert rc.gaps() == [], rc.gaps()


# -- C · la regla de pertinencia está escrita y es la que se aplica ---------------------------------------------------

def test_c1_la_regla_esta_declarada_y_dice_que_no_es_un_juicio():
    regla = rc.PERTINENCE_RULE
    assert "EN CONTRA" in regla
    assert "nunca un juicio" in regla and "puntaje" in regla


def test_c2_la_regla_se_aplica_y_no_se_declara():
    """Control positivo: si el contexto apuntara a la embolia, la pertinencia se invertiría."""
    original = dict(rc.CONTEXT_POINTS_AT)
    try:
        rc.CONTEXT_POINTS_AT["availability"] = ("pulmonary_embolism",)
        invertido = {f["family"]: f["pertinent"] for f in rc.pairings()}
        assert invertido == {"pulmonary_embolism": False, "pneumonia": True}, invertido
    finally:
        rc.CONTEXT_POINTS_AT.clear()
        rc.CONTEXT_POINTS_AT.update(original)
    assert [(f["family"], f["pertinent"]) for f in rc.pairings()] == \
        [("pulmonary_embolism", True), ("pneumonia", False)]


# -- D · lo entregado y su uso, separados ------------------------------------------------------------------------

def test_d1_son_dos_preguntas_con_dos_fuentes_distintas():
    """La separación que el mandato pide, hecha cumplir por el contrato de la lectura."""
    sep = rc.what_is_delivered_versus_what_is_used()
    assert sep["delivered"]["source"] != sep["used"]["source"]
    assert sep["delivered"]["provenance"] == ef.AUTHORED
    assert "lo que el residente escribió" in sep["used"]["source"]
    assert sep["delivered"]["is_a_judgement"] is False and sep["used"]["is_a_judgement"] is False


def test_d2_el_uso_no_se_infiere_de_la_entrega_ni_del_resultado():
    sep = rc.what_is_delivered_versus_what_is_used()
    no_se_infiere = sep["used"]["cannot_be_inferred_from"]
    assert "que el contexto se haya entregado" in no_se_infiere
    assert "que el manejo haya sido correcto" in no_se_infiere
    assert "que el manejo haya sido incorrecto" in no_se_infiere


def test_d3_la_ausencia_no_es_desempeno_insuficiente():
    sep = rc.what_is_delivered_versus_what_is_used()
    assert "la ausencia NO es desempeño insuficiente" in sep["used"]["provenance"]
    assert "leer la ausencia como fracaso" in sep["never"]
    assert "sumar las dos" in sep["never"]


def test_d4_nada_de_esto_es_una_oportunidad_ni_un_caso_ni_un_puntaje():
    no_es = rc.summary()["this_is_not"]
    for clave in ("una oportunidad declarada", "un caso creado", "un puntaje",
                  "evidencia de que el residente usó el contexto"):
        assert clave in no_es, clave
    for f in rc.pairings():
        assert f["approval"] == rc.PROPOSED


# -- E · esta capa no toca nada ----------------------------------------------------------------------------------

def test_e1_no_se_toco_el_catalogo_ni_el_banco_ni_el_nucleo():
    import subprocess
    from pathlib import Path
    salida = subprocess.run(["git", "diff", "--name-only", "HEAD"], capture_output=True, text=True,
                            cwd=str(Path(__file__).parent)).stdout
    tocados = [l for l in salida.split() if l]
    for prohibido in ("clinical_core/", "cognitive_catalog.py", "clinical_cases.py", "encounter_framing.py",
                      "family_parser.py", "active_order_context.py"):
        assert not any(t == prohibido or t.startswith(prohibido) for t in tocados), (prohibido, tocados)


def test_e2_un_desafio_desconocido_no_inventa_contexto():
    assert ef.recent_case_context_of("NO-EXISTE") is None
    assert ef.recent_case_context_of(None) is None
    assert ef.recent_case_context_of("") is None
