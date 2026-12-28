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
    assert por_familia["pneumonia"]["direction"] == rc.CONCORDANT
    assert por_familia["pulmonary_embolism"]["direction"] == rc.DISCORDANT


def test_b2_las_dos_direcciones_son_observables_y_ninguna_es_un_adorno():
    """Decisión docente del 2026-12-28: las dos situaciones se conservan. Lo que cambia es QUÉ se observa."""
    filas = rc.pairings()
    assert all(f["observable"] for f in filas), filas
    observados = {f["direction"]: f["what_is_observed"] for f in filas}
    assert len(set(observados.values())) == 2, "cada dirección observa algo distinto"
    assert "USA" in observados[rc.CONCORDANT] and "sostiene" in observados[rc.CONCORDANT]
    assert "REEVALÚA" in observados[rc.DISCORDANT]


def test_b3_considerar_informacion_pertinente_no_se_penaliza():
    """El núcleo de la decisión: en la dirección concordante el contexto ERA pertinente, y usarlo no es un error."""
    for f in rc.pairings():
        assert f["penalises_considering_pertinent_information"] is False, f["family"]
    assert "NO es un error y no se penaliza" in rc.WHAT_IS_OBSERVABLE[rc.CONCORDANT]
    assert "nunca se penaliza automáticamente" in rc.OBSERVATION_RULE
    assert "una penalización por considerar información pertinente" in rc.summary()["this_is_not"]


def test_b4_tampoco_se_premia_por_si_solo_seguir_un_contexto_concordante():
    """La simétrica: acertar siguiendo el turno anterior no demuestra que comprobara nada."""
    assert "tampoco se premia por sí solo" in rc.OBSERVATION_RULE
    assert "en vez de darla por buena" in rc.WHAT_IS_OBSERVABLE[rc.CONCORDANT]


def test_b5_no_reevaluar_no_es_por_si_solo_desempeno_insuficiente():
    assert "no es, por sí solo, desempeño insuficiente" in rc.WHAT_IS_OBSERVABLE[rc.DISCORDANT]
    assert "el encuentro no diera la oportunidad" in rc.WHAT_IS_OBSERVABLE[rc.DISCORDANT]


def test_b6_las_dos_direcciones_tienen_pacientes_reales_en_el_banco():
    """Las dos situaciones están DISPONIBLES hoy, que es lo que la decisión pide conservar."""
    disponibles = rc.both_directions_are_available()
    assert disponibles[rc.CONCORDANT] == ("pneumonia",)
    assert disponibles[rc.DISCORDANT] == ("pulmonary_embolism",)
    import clinical_cases as clc
    for fila in rc.pairings():
        esperadas = {v["id"] for v in clc.FAMILIES[fila["family"]]["variants"]}
        assert set(fila["variants"]) == esperadas, fila["family"]


def test_b7_no_falta_ninguna_de_las_dos_situaciones():
    """Un hueco es ahora que falte CUALQUIERA de las dos, no sólo la discordante."""
    assert rc.gaps() == [], rc.gaps()


# -- C · la regla retirada se conserva, y la vigente se aplica -------------------------------------------------------

def test_c1_el_criterio_retirado_se_conserva_con_su_motivo():
    """No se borra lo que se declara superado: el contrato de versionado del proyecto lo exige."""
    retirada = rc.RETIRED_PERTINENCE_RULE
    assert retirada["retired_on"] == "2026-12-28"
    assert "decisión docente" in retirada["retired_by"]
    assert "adorno" in retirada["why"]
    assert "EN CONTRA" in retirada["rule"], "se conserva literal, no parafraseada"


def test_c2_la_regla_vigente_dice_que_observa_y_que_no_es_un_juicio():
    regla = rc.OBSERVATION_RULE
    assert "UTILIZA" in regla and "REEVALÚA" in regla
    assert "ninguna se descarta" in regla
    assert "nunca un juicio" in regla and "puntaje" in regla


def test_c3_la_direccion_se_deriva_y_no_se_declara():
    """Control positivo: si el contexto apuntara a la embolia, las direcciones se invierten —y las dos siguen
    observables, que es justo lo que la regla anterior no habría hecho."""
    original = dict(rc.CONTEXT_POINTS_AT)
    try:
        rc.CONTEXT_POINTS_AT["availability"] = ("pulmonary_embolism",)
        invertido = {f["family"]: f["direction"] for f in rc.pairings()}
        assert invertido == {"pulmonary_embolism": rc.CONCORDANT, "pneumonia": rc.DISCORDANT}, invertido
        assert all(f["observable"] for f in rc.pairings()), "las dos siguen observables al invertirse"
    finally:
        rc.CONTEXT_POINTS_AT.clear()
        rc.CONTEXT_POINTS_AT.update(original)
    assert [(f["family"], f["direction"]) for f in rc.pairings()] == \
        [("pulmonary_embolism", rc.DISCORDANT), ("pneumonia", rc.CONCORDANT)]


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
                  "evidencia de que el residente usó el contexto",
                  "una penalización por considerar información pertinente"):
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
    import test_phase6_transition_analysis as _tr6
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Ver `test_phase6_transition_analysis.undeclared_edits`: lo demás sigue prohibido sin excepción, y un archivo
    # del núcleo editado fuera de esa declaración pone esta guarda roja igual que antes.
    assert _tr6.undeclared_edits(tocados, forbidden=("cognitive_catalog.py", "clinical_cases.py", "encounter_framing.py", "family_parser.py", "active_order_context.py",)) == [], tocados


def test_e2_un_desafio_desconocido_no_inventa_contexto():
    assert ef.recent_case_context_of("NO-EXISTE") is None
    assert ef.recent_case_context_of(None) is None
    assert ef.recent_case_context_of("") is None
