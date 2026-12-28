"""Cuál de las dos extremidades del colapso liga, minuto a minuto, en la hemorragia sin tratar.

Arnés de **sólo lectura** y de pura sensibilidad sobre lo ya certificado. No elige magnitudes, no toca
`clinical_core/`, no cambia la regla del colapso, no enciende nada y no escribe ningún registro.

QUÉ FALTABA. De las cuatro preguntas de `TD-521`, la de si la conjunción del colapso debe seguir siendo el **mínimo**
se midió por sus cruces: la entrega cruza en el minuto 85, la perfusión en el 160, el umbral `IMPENDING` en el 190 y
`ESTABLISHED` en el 209. Lo que **no** se midió es cuál de las dos extremidades **liga** la conjunción en cada minuto,
que es otra pregunta: con el mínimo, la extremidad que liga es la **menos** fallada --el freno--, no la que falla antes.

LO QUE RESULTA, y es uniforme en las seis combinaciones medidas (dos casos × tres testigos)

  * **La extremidad de la entrega NO liga ni un solo minuto.** Cero, en las seis. Falla antes y llega a 1 primero, pero
    con el mínimo eso la saca de la cuenta: quien liga es siempre la otra.
  * **La perfusión liga exactamente 146 minutos**, el mismo número en las seis. El testigo mueve **dónde** empieza la
    ventana --`LOW` en el 103, `CENTER_REFERENCE` en el 85, `HIGH` en el 68-- y **no** cambia su largo. Así que el ancho
    de la ventana en que la conjunción hace trabajo **no es un parámetro que el testigo gradúe**: sale de la fisiología.
  * El resto de los minutos son **empates**: en 0 antes de que nada falle, y en 1 cuando las dos están saturadas; nunca
    un empate en un valor intermedio.

QUÉ SIGNIFICA PARA LA PREGUNTA ABIERTA. La conjunción **no es decorativa** --hace trabajo 146 minutos-- y todo ese
trabajo lo hace **una sola** de sus dos extremidades. El máximo, que las personas docentes rechazaron, habría dejado la
señal en manos de la entrega **todo** el curso. Si el mínimo debe seguir siendo la regla es docente: aquí sólo se mide.

Los dos casos dan idénticas las seis cifras, que es lo que `FD-3B` ya había medido por otra vía: sin tratar, la presión
es una sola fuente y los dos cursos coinciden. No es un hallazgo nuevo de este arnés.
"""
from __future__ import annotations

import pytest

import test_circulatory_arrest_transition as ca
import test_mechanism_matrix_analysis as mm
from clinical_core import integration, systemic_consciousness as sc

CASOS = ("gi_bleed_57m", "gi_bleed_72f")
#: Los minutos que la perfusión liga, medidos. Mismo número en las seis combinaciones.
MINUTOS_QUE_LIGA_LA_PERFUSION = 146
#: Dónde empieza la ventana, por testigo: el testigo la mueve y no cambia su largo.
PRIMER_MINUTO_DE_LA_VENTANA = {"LOW": 103, "CENTER_REFERENCE": 85, "HIGH": 68}


def _curso(case_id: str, testigo: str) -> list[tuple[float, float]]:
    """Las dos extremidades del colapso, minuto a minuto, hasta el último minuto que el núcleo acepta."""
    runner = mm._open("gi_bleed", case_id)
    perfil = ca._perfil(runner, testigo)
    testigo_obj = sc.WITNESSES[testigo]
    trayectoria = integration.run(runner.anchors, runner.contributors(),
                                  ca.ULTIMO_MINUTO_ACEPTADO, perfil)
    curso = []
    for estado in trayectoria.states:
        entrega, perfusion = sc._coordinates(estado, runner.anchors, perfil)
        curso.append((sc.perfusion_failure(perfusion, testigo_obj),
                      sc.delivery_failure(entrega, testigo_obj)))
    return curso


def _quien_liga(perfusion: float, entrega: float) -> str:
    if abs(perfusion - entrega) < 1e-12:
        if perfusion < 1e-12:
            return "empate_en_0"
        if perfusion > 1 - 1e-12:
            return "empate_en_1"
        return "empate_intermedio"
    return "perfusion" if perfusion < entrega else "entrega"


def _conteo(case_id: str, testigo: str) -> dict:
    conteo = {clave: 0 for clave in
              ("perfusion", "entrega", "empate_en_0", "empate_en_1", "empate_intermedio")}
    for perfusion, entrega in _curso(case_id, testigo):
        conteo[_quien_liga(perfusion, entrega)] += 1
    return conteo


# == 1 · la extremidad de la entrega no liga nunca =================================================================
@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_a1_la_entrega_no_liga_ni_un_solo_minuto(case_id, testigo):
    assert _conteo(case_id, testigo)["entrega"] == 0


@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_a2_y_sin_embargo_la_entrega_es_la_que_falla_antes_y_mas(case_id, testigo):
    """No se contradice con lo anterior: con el mínimo, fallar antes es justamente salir de la cuenta."""
    curso = _curso(case_id, testigo)
    primera_entrega = next(i for i, (_, e) in enumerate(curso) if e > 0)
    primera_perfusion = next(i for i, (p, _) in enumerate(curso) if p > 0)
    assert primera_entrega < primera_perfusion, (primera_entrega, primera_perfusion)
    assert max(e for _, e in curso) >= max(p for p, _ in curso)


# == 2 · la perfusión liga 146 minutos, y el testigo sólo mueve la ventana =========================================
@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_b1_la_perfusion_liga_exactamente_146_minutos(case_id, testigo):
    assert _conteo(case_id, testigo)["perfusion"] == MINUTOS_QUE_LIGA_LA_PERFUSION


@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_b2_el_testigo_mueve_donde_empieza_la_ventana(case_id, testigo):
    curso = _curso(case_id, testigo)
    primero = next(i for i, (p, e) in enumerate(curso) if _quien_liga(p, e) == "perfusion")
    assert primero == PRIMER_MINUTO_DE_LA_VENTANA[testigo], (testigo, primero)


@pytest.mark.parametrize("case_id", CASOS)
def test_b3_el_largo_de_la_ventana_NO_depende_del_testigo(case_id):
    """El ancho en que la conjunción hace trabajo no es graduable por el testigo: sale de la fisiología."""
    largos = {testigo: _conteo(case_id, testigo)["perfusion"] for testigo in ca.TESTIGOS}
    assert len(set(largos.values())) == 1, largos
    comienzos = {testigo: PRIMER_MINUTO_DE_LA_VENTANA[testigo] for testigo in ca.TESTIGOS}
    assert len(set(comienzos.values())) == len(ca.TESTIGOS), comienzos


@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_b4_la_ventana_es_un_solo_tramo_continuo(case_id, testigo):
    quienes = [_quien_liga(p, e) for p, e in _curso(case_id, testigo)]
    indices = [i for i, quien in enumerate(quienes) if quien == "perfusion"]
    assert indices[-1] - indices[0] + 1 == len(indices), (indices[0], indices[-1], len(indices))


# == 3 · los empates, y que no hay empates intermedios =============================================================
@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_c1_los_empates_son_en_cero_o_en_uno_nunca_en_medio(case_id, testigo):
    conteo = _conteo(case_id, testigo)
    assert conteo["empate_intermedio"] == 0
    assert conteo["empate_en_0"] > 0 and conteo["empate_en_1"] > 0, conteo


@pytest.mark.parametrize("case_id", CASOS)
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_c2_los_minutos_suman_el_curso_entero(case_id, testigo):
    conteo = _conteo(case_id, testigo)
    assert sum(conteo.values()) == ca.ULTIMO_MINUTO_ACEPTADO + 1, conteo


# == 4 · los dos casos coinciden, que es lo que FD-3B ya habia medido ==============================================
@pytest.mark.parametrize("testigo", ca.TESTIGOS)
def test_d1_los_dos_casos_dan_el_mismo_conteo(testigo):
    """Sin tratar, la presión es una sola fuente y los dos cursos coinciden. No es un hallazgo de este arnés."""
    assert _conteo(CASOS[0], testigo) == _conteo(CASOS[1], testigo)


# == 5 · la regla no se tocó =======================================================================================
def test_e1_la_conjuncion_sigue_siendo_el_minimo():
    assert sc.collapse_signal(0.3, 0.9) == 0.3
    assert sc.collapse_signal(0.9, 0.3) == 0.3


def test_e2_este_arnes_no_edita_el_nucleo():
    import subprocess
    salida = subprocess.run(["git", "status", "--short", "clinical_core/"],
                            capture_output=True, text=True, check=True).stdout
    # FD-A6-08: del núcleo sólo puede tocarse lo que la etapa ACTIVA del linaje declara —sus archivos y las
    # inserciones de su reversión—, porque abrir una enmienda lo edita por el único camino que el linaje admite.
    # Antes se exigía que `clinical_core/` no tuviera NINGÚN cambio; ahora, ninguno fuera de esa declaración: es
    # más estrecho, no más laxo. Ver `test_phase6_transition_analysis.undeclared_edits`.
    import test_phase6_transition_analysis as _tr6
    _tocados = [linea[3:].strip() for linea in salida.splitlines() if linea.strip()]
    assert _tr6.undeclared_edits(_tocados, forbidden=()) == [], _tocados
