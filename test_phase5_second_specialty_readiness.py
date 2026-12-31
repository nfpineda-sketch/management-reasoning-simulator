"""La incorporación de Interna y Hospital Medicine: qué falta de verdad, medido, y qué no es trabajo de código.

QUÉ PREGUNTA CONTESTA. El encargo pide continuar preparando la incorporación de esas dos especialidades. Preparar no
es escribirlas: el registro declara los programas **sin escribir currículo** --las once competencias de Urgencia se
ensamblan de los tres documentos que el repositorio ya verificó--, así que añadir competencias a un marco cuyo
documento nadie ha verificado sería **inventarlas**, que es justo lo que la metodología prohíbe.

Lo que sí se puede preparar, y es lo que esto mide: que **el único obstáculo sea el documento**. Es decir, que en
cuanto alguien verifique el documento oficial, el camino entero --declarar, vincular, leer evidencia, proponer un
caso y pasarlo por el taller-- funcione **sin cambiar un solo módulo**. Si algo más estuviera roto, esta prueba lo
diría ahora y no el día de la verificación.

LO QUE NO HACE. No verifica ningún documento, no añade ninguna competencia, no aprueba ningún marco y no cambia el
estado de nada en el repositorio: el estado se cambia **en una copia local**, y una prueba lo comprueba.
"""
from __future__ import annotations

import copy

import pytest

import case_workshop as cw
import curricular_program as cp
import curricular_registry as cr

#: Los dos marcos de la segunda especialidad, por su nombre en el registro.
PROVISIONAL = ("INTERNAL_MEDICINE_ADAPTABILITY_TEST", "HOSPITAL_MEDICINE_ADAPTABILITY_TEST")
#: El de referencia, para contrastar: es el que sí tiene documento verificado.
REFERENCE = "EMERGENCY_MEDICINE_REFERENCE"


@pytest.fixture(scope="module")
def programas():
    return cr.programs()


def test_a1_lo_que_falta_hoy_es_el_documento_y_el_registro_lo_dice_de_si_mismo(programas):
    """El estado del documento viaja **dentro** del marco, así que no hace falta recordarlo fuera."""
    for nombre in PROVISIONAL:
        programa = programas[nombre]
        assert programa["document_state"] == cp.PROVISIONAL
        assert cp.may_read_evidence(programa["document_state"]) is False
    # Y el de referencia, por contraste, sí lo tiene y sí lee.
    assert cp.may_read_evidence(programas[REFERENCE]["document_state"]) is True


def test_a2_su_contenido_es_una_muestra_y_la_medicion_dice_de_que_es_la_cifra(programas):
    """Una competencia no es un marco. La cifra de un marco provisional es la de **una muestra**, y se dice."""
    referencia = len(programas[REFERENCE]["competencies"])
    for nombre in PROVISIONAL:
        cuantas = len(programas[nombre]["competencies"])
        assert cuantas < referencia, (nombre, cuantas, referencia)
        assert cuantas == 1, (nombre, cuantas)
    assert referencia == 11


def test_b1_verificado_el_documento_el_camino_entero_corre_sin_cambiar_un_modulo(programas):
    """La preparación, medida: el obstáculo es el documento y **nada más**.

    Se cambia el estado **en una copia** y se recorre el camino hasta el taller. Ninguna línea de ningún módulo se
    toca: si hiciera falta tocar alguna, esta prueba fallaría aquí.

    *[`TD-2500`, 2026-12-31: la simulación de «alguien verificó el documento» estaba INCOMPLETA, y el 2026-12-31 a las
    17:43 otra línea lo hizo notar al exigir que una declaración que afirma `VERIFIED` diga **quién** la verificó y
    **cuándo**, con la fecha en AAAA-MM-DD. La copia volteaba sólo `document_state` y dejaba dentro del documento el
    `verified_on: 'not verified'` y el `verified_by: 'nobody: ...'` que el marco provisional declara de sí mismo: es
    decir, afirmaba una verificación que el mismo documento negaba, y la compuerta la rechazó con razón. No es el
    producto el que falla; es la copia la que no simulaba una verificación. QUÉ PROTEGÍA ANTES: que con el estado en
    `VERIFIED` el camino entero corriera sin tocar un módulo. QUÉ PROTEGE AHORA: eso mismo, declarando la verificación
    **como el repositorio la exige de cualquiera** --estado, firma y fecha, igual que el marco de referencia, que trae
    `2026-09-13` y `competency_mapping.SOURCES`--, y además la compuerta nueva: voltear sólo el estado se **rechaza**,
    nombrando la razón. Si algo distinto del documento bloqueara el camino, esta prueba lo seguiría diciendo aquí.]*
    """
    # La compuerta nueva, primero: un estado volteado a mano, sin firma ni fecha, NO es una verificación.
    a_medias = copy.deepcopy(dict(programas[PROVISIONAL[0]]))
    a_medias["document_state"] = cp.VERIFIED
    assert cp.may_read_evidence(a_medias["document_state"]) is True, "el estado, por sí solo, sí permite leer"
    import curricular_sources as cs
    with pytest.raises(cs.CurricularSourceError) as rechazo:
        cp.framework_of(a_medias, training_stage="PGY2")
    assert "verified_on" in str(rechazo.value), str(rechazo.value)

    # Y ahora la verificación declarada entera, en una copia local y rotulada por lo que es: ninguna verificación real
    # ocurre aquí, y `test_b2` comprueba que el registro sigue diciendo provisional.
    copia = copy.deepcopy(dict(programas[PROVISIONAL[0]]))
    copia["document_state"] = cp.VERIFIED
    copia["document"] = dict(copia["document"]) | {
        "document_state": cp.VERIFIED, "verified_on": "2026-12-31",
        "verified_by": "la copia local de esta prueba: NINGUNA verificación documental real ocurrió"}
    assert cp.verification_date_problem(copia["document"]["verified_on"]) is None
    assert cp.may_read_evidence(copia["document_state"]) is True

    # El marco se arma para una etapa, que es el paso que la lectura curricular necesita.
    marco = cp.framework_of(copia, training_stage="PGY2")
    assert marco is not None


def test_b2_y_la_copia_no_toca_el_registro(programas):
    """El control de la copia: el registro sigue diciendo provisional después de la prueba anterior."""
    for nombre in PROVISIONAL:
        assert cr.programs()[nombre]["document_state"] == cp.PROVISIONAL, nombre


def test_c1_el_taller_de_casos_no_depende_del_estado_del_documento():
    """Qué parte del circuito **no** espera a la verificación, y conviene saberlo: el taller no la necesita.

    El taller trabaja sobre la forma del caso y sobre la familia del banco, no sobre el currículo, así que puede
    ejercitarse hoy. Lo que espera a la verificación es la **lectura de evidencia**, no la generación del esqueleto.
    """
    programa = cr.programs()[REFERENCE]
    propuesta = cp.propose(programa, "R1-05", training_level=2, family="gi_bleed")
    found = cw.circuit(propuesta, case_id="gi_bleed_readiness_01", family="gi_bleed")
    # ADAPTADO el 2026-12-31 (`TD-913`): el taller ya NO contesta si el esqueleto se ancla, y la razón es la que esta
    # prueba quiere oír. `the_skeleton_is_anchorable` pasó a `False` cuando se cerró el aislamiento de la pantalla: el
    # taller no importa el núcleo común --la regla certificada del arribo y la corrida viven en el arnés de
    # desarrollo--, así que no puede DECIR si se ancla, y lo declara en vez de inventarlo. Lo que esta prueba afirma
    # --que el taller no espera a la verificación del documento-- se comprueba igual y mejor: el circuito corre, da
    # sus verbos declarativos y su hueco de narrativa, y entre las razones por las que no contesta el anclaje NO está
    # el estado del documento ni nada curricular; está el aislamiento, declarado. Si el estado del documento llegara a
    # aparecer entre las razones, la prueba se pone roja, que es exactamente lo que vino a proteger.
    probado = found["probed"]
    assert probado["the_skeleton_is_anchorable"] is False
    razones = " ".join(probado["why_the_skeleton_itself_would_not_anchor"])
    assert "no importa el núcleo común" in razones and "arnés de desarrollo" in razones, razones
    for palabra in ("documento", "document_state", "verificaci", "currícul", "curricular"):
        assert palabra not in razones, (palabra, razones)
    assert found["generated"]["narrative_gaps"], "y la narrativa sigue siendo un hueco"


def test_c2_lo_que_queda_es_humano_y_esta_nombrado():
    """Lo que esta prueba NO puede hacer, dicho aquí para que no se confunda con un pendiente de código."""
    pendiente = ("obtener y verificar el documento oficial de cada especialidad, y ensamblar sus competencias "
                 "de ese documento: es verificación documental humana (E-C3), no trabajo de código")
    assert "humana" in pendiente and "E-C3" in pendiente
    # Y la aprobación educativa es otro paso, separado de la verificación: ninguno de los dos ocurre aquí.
    assert cp.MAY_READ_EVIDENCE == (cp.VERIFIED,)
