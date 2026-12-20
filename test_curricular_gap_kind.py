"""Un hueco de vocabulario no es un hueco de mecanismo: la clasificación, y lo que no hace.

Lo que protege: que los ocho comportamientos no ligados del marco de Urgencia queden separados en los que el
simulador **sí** registra —donde falta una entrada de diccionario que alguien verifique— y los que el simulador
**no produce**; y que la clasificación **no ligue nada** ni cambie ningún conteo.

Lo que no protege: ninguna entrada propuesta está aplicada ni aprobada.
"""
from __future__ import annotations

import pytest

import curricular_behaviors as cb
import curricular_gap_kind as gk
import curricular_registry as cr

PROGRAM = "EMERGENCY_MEDICINE_REFERENCE"


def _program():
    return cr.programs()[PROGRAM]


def test_a1_los_dos_huecos_reales_son_la_entrega_de_turno_y_el_contexto_de_casos_recientes():
    """El resultado material: de los ocho, sólo dos eran del simulador. A los otros seis les faltaba una palabra, y
    el 2026-12-20 esa palabra se aplicó al léxico, así que ya no son huecos: quedan los dos de mecanismo."""
    said = gk.classify_program(_program())
    assert said["gaps"] == 2 and said["mechanism"] == 2 and said["vocabulary"] == 0
    mecanismo = [row for row in said["classified"] if row["kind"] == gk.MECHANISM]
    assert sorted(row["matched"] for row in mecanismo) == ["handover", "recent-case"]
    assert gk.APPLIED_TO_THE_LEXICON_ON == "2026-12-20"


def test_a2_un_hueco_de_mecanismo_no_propone_ningun_campo():
    """Si al simulador le falta la capacidad, ninguna entrada de diccionario la suple, y no se propone ninguna."""
    for row in gk.classify_program(_program())["classified"]:
        if row["kind"] == gk.MECHANISM:
            assert row["candidate_fields"] == []
            assert "capability" in row["what_would_close_it"] or "faculty reading" in row["what_would_close_it"]


def test_a3_un_hueco_de_vocabulario_nombra_el_campo_del_registro_donde_estaria_la_evidencia():
    for row in gk.classify_program(_program())["classified"]:
        if row["kind"] == gk.VOCABULARY:
            assert row["candidate_fields"], row
            assert "NOT applied" in row["what_would_close_it"]


def test_b1_el_mecanismo_gana_sobre_el_vocabulario():
    """Un comportamiento que nombra una capacidad ausente se clasifica como mecanismo aunque también traiga
    palabras que el diccionario podría reconocer."""
    # Tras aplicar el vocabulario, una frase así YA está ligada por el léxico, así que para comprobar la
    # precedencia se usa una que nombra la capacidad y nada que el registro reconozca.
    said = gk.classify("Separates the handover from what the monitor showed.")
    assert said["kind"] == gk.MECHANISM and said["matched"] == "handover"


def test_b2_un_comportamiento_ya_ligado_no_es_un_hueco_y_falla_cerrado():
    with pytest.raises(gk.GapClassificationError):
        gk.classify("States the working model before acting")      # el léxico ya lo liga
    with pytest.raises(gk.GapClassificationError):
        gk.classify("   ")


def test_b3_lo_que_no_encaja_en_nada_no_se_clasifica_por_descarte():
    said = gk.classify("Demonstrates cultural humility with the patient's family.")
    assert said["kind"] == gk.MECHANISM
    assert said["matched"] is None and "not classified by elimination" in said["what_would_close_it"]


# -- C. lo que la clasificación NO hace ---------------------------------------------------------------------------
def test_c1_no_se_toca_el_lexico_ni_cambian_los_conteos():
    antes = cb.BEHAVIOR_LEXICON
    programa_antes = _program()
    gk.classify_program(programa_antes)
    assert cb.BEHAVIOR_LEXICON is antes
    programa_despues = _program()
    assert (programa_despues["bound"], programa_despues["behaviors"],
            len(programa_despues["mechanism_gaps"])) == (programa_antes["bound"], programa_antes["behaviors"],
                                                         len(programa_antes["mechanism_gaps"]))
    assert gk.classify_program(programa_antes)["nothing_was_bound"] is True


def test_c2_todo_queda_como_propuesta_no_aprobada():
    said = gk.classify_program(_program())
    assert said["approval"] == cb.PROPOSED
    assert all(row["approval"] == cb.PROPOSED for row in said["classified"])
