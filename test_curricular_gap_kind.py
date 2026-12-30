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


def test_a1_los_dos_huecos_del_encuadre_se_cerraron_y_los_que_quedan_son_otros_tres():
    """`FD-GREEN-03`. Reemplaza a `test_a1_los_dos_huecos_reales_son_la_entrega_de_turno_y_el_contexto_de_casos_recientes`.

    Aquella prueba protegía que los DOS huecos de mecanismo fueran exactamente el traspaso y el contexto de caso
    reciente. Esta protege lo mismo, con el sujeto donde quedó: esos dos **ya no son huecos** —y se exige que digan
    qué los cerró en vez de desaparecer—, y el censo que queda es exactamente lo que la fuente única declara.

    Qué lo movió, y es crecimiento, no pérdida: el trabajo del encuadre (AJ6/AI3, versión `CT-4` del registro,
    `9147db22`) llevó al registro el USO que el residente hizo del encuadre —`framing_use`, aparte del material, que
    sigue en `context`— y el léxico nombró esa ranura, de modo que `R1-07·b1` y `R2-03·b2` quedaron ligados por
    evidencia de CONDUCTA. Y antes de eso, la decisión docente del 2026-12-28 sobre `TD-250` (`23b952e3`) hizo que
    la clase del hueco la gobierne la fuente única (`curricular_behaviors`) y derivó una cuarta clase,
    `GAP_EVIDENCE_CLASS`, que convirtió `R2-04·b3` en hueco y reclasificó los dos de `R1-06` de vocabulario a
    mecanismo. Por eso el censo es 3/3/0 y no 4/2/2.
    """
    said = gk.classify_program(_program())
    # 2026-12-30: 30 -> 29 vinculados y 3 -> 4 huecos. Lo movio la tercera afirmacion del mandato --«registrar
    # una decision o una reevaluacion no demuestra que el residente comprende sus consecuencias»--, aplicada
    # como regla derivada: es debil para razonamiento todo campo declarado para una clase que no exige
    # razonamiento, asi que entran los dos campos de la reevaluacion. El unico comportamiento que se mueve es
    # `R3-01.b2`, y los HUECOS SUBEN: es la unica direccion en que esta regla puede mover el conteo
    # (`docs/PHASE13_CURRICULAR_CAPTURE_BRIDGE.md`, TD-836).
    assert said["gaps"] == 4 and said["mechanism"] == 4 and said["vocabulary"] == 0
    mecanismo = [row for row in said["classified"] if row["kind"] == gk.MECHANISM]
    assert sorted(row["behavior_id"] for row in mecanismo) == ["R1-06·b1", "R1-06·b2", "R2-04·b3",
                                                               "R3-01·b2"], mecanismo
    # y en la otra dirección, que es lo que esta prueba hereda: los dos del encuadre salieron del censo porque se
    # CERRARON, y su declaración lo dice en vez de desaparecer
    assert sorted(cb.CLOSED_GAPS) == ["R1-07·b1", "R2-03·b2"]
    for behavior_id in cb.CLOSED_GAPS:
        closed = cb.declared_gap(behavior_id)
        assert closed["status"] == "CLOSED" and closed["what_closed_it"]
        assert behavior_id not in {row["behavior_id"] for row in said["classified"]}
    assert gk.APPLIED_TO_THE_LEXICON_ON == "2026-12-20"


def test_a2_un_hueco_de_mecanismo_no_propone_ningun_campo():
    """Si al simulador le falta la capacidad, ninguna entrada de diccionario la suple, y no se propone ninguna."""
    for row in gk.classify_program(_program())["classified"]:
        if row["kind"] == gk.MECHANISM:
            # A · lo que esta guarda protege, intacto. Estaba roja por un DEFECTO REAL del clasificador, reparado el
            #     2026-12-29 en `curricular_gap_kind.classify_binding` (`FD-GREEN-04`) y no aquí: la rama del hueco
            #     declarado rellenaba `candidate_fields` con los `corroborating_fields` o con la lectura de
            #     vocabulario que la clase declarada acababa de descartar. Las dos viajan ahora con su propio nombre.
            assert row["candidate_fields"] == []
            # B · y su cierre nombra algo que una entrada de diccionario no es. Las dos palabras que esta línea
            #     buscaba --«capability» y «faculty reading»-- eran las de las DOS frases que este módulo escribe por
            #     sí mismo; la decisión docente del 2026-12-28 sobre `TD-250` (`23b952e3`) añadió una tercera vía, la
            #     del hueco DECLARADO, que trae su propio texto y dice lo mismo en prosa («a slot of the encounter
            #     where the resident states…», «a faculty decision…», «el encuentro gana una casilla donde el
            #     residente lo exprese»). Se nombran las formas en vez de ablandar la guarda, y se añade lo que la
            #     guarda nunca llegó a exigir: que el cierre **no** sea la entrada de léxico de la rama de
            #     vocabulario, cuyo texto es el único que dice «NOT applied».
            said = row["what_would_close_it"]
            assert any(word in said for word in ("capability", "faculty reading", "faculty decision",
                                                 "slot of the encounter", "slot where the resident",
                                                 "casilla donde el residente")), (row["behavior_id"], said)
            assert "NOT applied" not in said, (row["behavior_id"], said)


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
    # 2026-12-29 (`FD-GREEN-06`): el ejemplo cambió porque el anterior --«Separates the handover from what the
    # monitor showed.»-- dejó de ser un hueco: el trabajo del encuadre (`CT-4`, `9147db22`) añadió al léxico la
    # entrada «separates the handover» -> `framing_use.handover_impression.words`, que es CONDUCTA, de modo que la
    # frase quedó ligada y `classify` falla cerrado con «it is already bound», que es lo correcto. Se usa otra que
    # (a) nombra la capacidad ausente --«handover», que sólo casa con una ruta de CONTEXTO y por tanto no liga-- y
    # (b) trae además palabras que un candidato de vocabulario SÍ reconoce --«remaining abnormalities»--, que es
    # exactamente la precedencia que esta prueba comprueba.
    frase = "Reconciles the handover with the remaining abnormalities."
    assert [w for words, _, _ in gk.VOCABULARY_CANDIDATES for w in words if w in frase.lower()], \
        "el ejemplo tiene que traer palabras que el vocabulario reconocería, o no prueba la precedencia"
    said = gk.classify(frase)
    assert said["kind"] == gk.MECHANISM and said["matched"] == "handover"
    assert said["candidate_fields"] == [], "y la precedencia no deja ninguna propuesta de diccionario detrás"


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
