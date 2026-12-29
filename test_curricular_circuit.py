"""Línea 3 puntos 2 y 3: el marco candidato de Interna y el circuito completo de generación de casos.

Lo que protege: que la preparación del marco, su verificación documental y su aprobación docente estén **separadas**
y que ninguna compre a las otras; que el circuito de ocho pasos se recorra de verdad para las dos especialidades; y
que donde se detiene, se detenga por la compuerta y no por un olvido.

Lo que no protege: ningún documento de Interna está verificado —los sitios oficiales están bloqueados desde esta
sesión—, ninguna competencia es criterio de evaluación y nada está habilitado para residentes.
"""
from __future__ import annotations

import pytest

import curricular_behaviors as cb
import curricular_capabilities as caps
import curricular_circuit as cc
import curricular_intake as ci
import curricular_internal_medicine as im
import curricular_registry as cr


# -- A. el marco candidato de Interna ---------------------------------------------------------------------------
def test_a1_las_tres_cosas_estan_separadas_y_solo_la_primera_esta_hecha():
    said = im.framework()["what_is_separated"]
    assert "done here" in said["1_preparation"]
    assert said["2_documentary_verification"].startswith("NOT done")
    assert said["3_faculty_approval"].startswith("NOT granted")


def test_a2_la_obtencion_del_documento_esta_bloqueada_y_se_dice_con_evidencia():
    said = im.DOCUMENT_ACCESS
    assert said["result"].startswith("connect_rejected")
    assert "www.acgme.org" in said["hosts"] and "www.royalcollege.ca" in said["hosts"]
    assert "curricular_intake" in said["delivery_path"]


def test_a3_el_marco_no_cita_ningun_documento_que_no_se_abrio():
    """La regla que ordena este marco: ninguna competencia trae un código ni una página inventados."""
    for competency in im.COMPETENCIES:
        assert competency["official_code"] == "" and competency["locator"] == ""
        assert competency["our_wording"].strip()
    for row in im.framework()["competencies"]:
        assert row["verification_pending"] == ["official_code", "locator", "the document's own wording"]


def test_a4_el_marco_trae_lo_que_el_simulador_aporta():
    said = im.framework()
    # 2026-12-28 (`TD-530`, `TD-531`): medido, 7 de 11. Dos de los cuatro que no ligan casan SOLO con rutas de
    # CONTEXTO --el traspaso y el contexto de caso reciente, que `CT-2` y `CT-3` trajeron al registro-- y el contexto
    # es material que el encuentro entrega, no conducta del residente: contarlo como ligado atribuiria a una persona
    # lo que hizo el simulador. Los otros dos son los de `R1-06`, y ahi hay una CONTRADICCION abierta entre el cierre
    # de vocabulario del 2026-12-20 y el `DECLARED_GAPS` del 2026-12-21 (`TD-531`): con aquellas dos entradas de
    # lexico este numero vuelve a 9, y sin ellas es 7. No se elige aqui.
    #
    # 2026-12-29 (`FD-GREEN-13`), conteo actualizado: **9 de 11**, y no por haber elegido aquel bando. El trabajo del
    # encuadre (AJ6/AI3, version `CT-4`, `9147db22`) resolvio la disyuntiva de otra manera: en vez de ligar los dos
    # comportamientos al material, le abrio al registro una ranura APARTE para lo que el residente hizo con el
    # material (`framing_use`) y el lexico nombra esa, de modo que lo que liga es CONDUCTA y el material sigue
    # contado como contexto. La guarda de abajo era por tanto la correcta y hoy no tiene a quien mirar: no queda
    # ningun comportamiento que case SOLO con contexto. Para que no quede vacia --una guarda que no mira nada no
    # protege nada-- se exige el invariante entero sobre los once: `records_in` y `context_only` nunca comparten un
    # campo, y `bound` sale de `records_in` y nunca de `context_only`.
    assert said["behaviors"] == 11 and said["bound"] == 9
    sin_ligar = [b for c in said["competencies"] for b in c["behaviors"] if not b["bound"]]
    assert len([b for b in sin_ligar if b["context_only"]]) == 0, "ya no queda ninguno que case solo con contexto"
    todos = [b for c in said["competencies"] for b in c["behaviors"]]
    for fila in todos:
        conducta = set(fila.get("records_in") or ())
        contexto = set(fila.get("context_only") or ())
        assert not conducta & contexto, fila
        assert bool(fila["bound"]) == bool(conducta), fila
    # y los dos del encuadre traen las dos cosas a la vez, cada una en su sitio: el uso en `framing_use` y el
    # material en `context`, nunca al revés
    encuadre = [b for b in todos if any(str(path).startswith("framing_use.") for path in (b.get("records_in") or ()))]
    assert len(encuadre) == 2, encuadre
    for fila in encuadre:
        assert all(str(path).startswith("framing_use.") for path in fila["records_in"]), fila
        assert all(str(path).startswith("context.") for path in fila["context_only"]), fila
        assert fila["bound"] is True, fila
    assert sorted(said["need_a_capability"]) == sorted(caps.CAPABILITIES)
    assert said["training_levels"] == [1, 2, 3, 4, 5]
    assert "verified none" in said["levels_need_verification"]
    assert "gi_bleed" in said["clinical_contexts"] and len(said["clinical_contexts"]) > 5


def test_a5_no_puede_leer_evidencia_real_y_la_puerta_lo_sostiene():
    said = im.framework()
    assert said["can_read_real_evidence"] is False
    assert said["document_state"] == ci.PROVISIONAL
    plantilla = im.intake_template()
    assert ci.check(plantilla) == ci.PROVISIONAL              # como está, la puerta la acepta provisional
    verificada = {**plantilla, "document_state": ci.VERIFIED}
    with pytest.raises(ci.IntakeError, match="placeholder"):   # y la rechaza si se declara verificada sin serlo
        ci.check(verificada)


def test_a6_el_registro_sirve_el_marco_candidato_y_sigue_provisional():
    # 2026-12-28: la separacion del 2026-12-22 saco la declaracion combinada de `programs()` y la dejo LEGIBLE
    # en `superseded_programs()`. Lo que esta prueba protege --que el marco candidato se sirve con sus seis
    # competencias, provisional y sin leer evidencia-- se comprueba donde la declaracion vive hoy.
    program = cr.superseded_programs()[cr.INTERNAL_HOSPITAL_MEDICINE]
    assert len(program["competencies"]) == len(im.COMPETENCIES) == 6
    assert cr.may_read_evidence(program) is False
    assert program["competencies"][0]["code"].startswith("IM-CANDIDATE")


# -- B. el circuito completo ---------------------------------------------------------------------------------------
def test_b1_los_ocho_pasos_estan_declarados_y_se_recorren():
    said = cc.walk("EMERGENCY_MEDICINE_REFERENCE", "R2-01")
    assert list(cc.STEPS) == said["completed_steps"]
    assert len(cc.STEPS) == 8


def test_b2_urgencia_llega_hasta_el_feedback_formativo():
    said = cc.walk("EMERGENCY_MEDICINE_REFERENCE", "R2-01")
    assert said["reached_the_end"] is True
    feedback = said["steps"]["formative_feedback"]
    assert feedback["read"] is True and feedback["behaviors_read"] > 0
    assert feedback["is_a_judgement"] is False
    assert "never a judgement" in feedback["stops_here"]


def test_b3_interna_se_detiene_en_el_paso_ocho_por_la_compuerta():
    """La demostración de que preparación, verificación y aprobación son tres cosas: el circuito recorre los ocho
    pasos y el octavo se niega, con el motivo de la compuerta y no con un error."""
    # 2026-12-28: tras la separacion del 2026-12-22, Interna es su propia declaracion y es la que recorre el circuito.
    said = cc.walk(cr.INTERNAL_MEDICINE,
                   cr.programs()[cr.INTERNAL_MEDICINE]["competencies"][0]["code"])
    assert said["completed_steps"] == list(cc.STEPS)
    assert said["reached_the_end"] is False
    feedback = said["steps"]["formative_feedback"]
    assert feedback["read"] is False
    assert "provisional" in feedback["refused_because"] or "not verified" in feedback["refused_because"]
    assert "the gate working" in feedback["says"]


def test_b4_la_propuesta_de_caso_se_detiene_antes_de_escribirlo():
    said = cc.walk("EMERGENCY_MEDICINE_REFERENCE", "R2-01")["steps"]["case_proposal"]
    assert said["behaviors_to_observe"]
    assert "not authorized" in said["stops_here"]


def test_b5_el_encuentro_es_uno_ya_registrado_y_no_uno_nuevo():
    said = cc.walk("EMERGENCY_MEDICINE_REFERENCE", "R2-01")["steps"]["simulated_encounter"]
    assert said["events"] > 0 and "already recorded" in said["source"] + said["stops_here"]
    assert "pilot stays postponed" in said["stops_here"]


def test_b6_los_mecanismos_del_contexto_clinico_son_los_que_la_familia_ya_modela():
    said = cc.walk("EMERGENCY_MEDICINE_REFERENCE", "R2-01", family="gi_bleed")["steps"]["physiological_mechanisms"]
    assert said["family"] == "gi_bleed" and said["variants"]
    assert "faculty decision" in said["says"]


def test_b7_lo_que_el_circuito_no_corre_falla_cerrado():
    with pytest.raises(cc.CircuitError):
        cc.walk("CARDIOLOGY", "R2-01")
    with pytest.raises(cc.CircuitError):
        cc.walk("EMERGENCY_MEDICINE_REFERENCE", "NO-SUCH")
    # El contexto inexistente lo rechaza la propuesta un paso antes, que es donde corresponde: el circuito no
    # duplica la comprobación, la deja en quien ya la hace.
    import curricular_program as cp
    with pytest.raises(cp.ProgramError, match="clinical context"):
        cc.walk("EMERGENCY_MEDICINE_REFERENCE", "R2-01", family="dermatitis")


def test_b8_las_dos_especialidades_recorren_el_mismo_circuito():
    said = cc.both_specialties()
    # 2026-12-28: la separación del 2026-12-22 dejó superada la declaración combinada y puso DOS en su lugar, así que
    # hoy el registro sirve tres programas. Lo que esta prueba protege no es cuántos son: es que TODOS recorran el
    # mismo circuito con la misma llamada, y que sólo el de documento verificado llegue al final.
    assert set(said) == set(cr.programs())
    assert said["EMERGENCY_MEDICINE_REFERENCE"]["reached_the_end"] is True
    provisionales = [pid for pid in said if pid != "EMERGENCY_MEDICINE_REFERENCE"]
    assert provisionales, "la prueba de adaptabilidad debe seguir declarada"
    for pid in provisionales:
        assert said[pid]["reached_the_end"] is False, pid
    for row in said.values():
        assert row["approval"] == cb.PROPOSED
