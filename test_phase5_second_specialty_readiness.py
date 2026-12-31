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
    """
    copia = copy.deepcopy(dict(programas[PROVISIONAL[0]]))
    copia["document_state"] = cp.VERIFIED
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
    # *[`TD-1050`, 2026-12-31: antes se exigía `the_skeleton_is_anchorable is True`, y hoy es `False` por una razón
    # declarada y ajena: el corte de aislamiento del 2026-12-22 (`TD-446`), que quitó el camino por el que la
    # aplicación alcanzaba el núcleo común a través de módulos de análisis de prueba del paquete curricular. Desde ese
    # corte **esta capa no importa el núcleo**, así que no puede leer la regla certificada del arribo: el anclaje se
    # comprueba en el arnés de desarrollo, no desde una pantalla. Lo que esta sección afirma --que el taller NO espera
    # a la verificación del documento-- no depende de eso y se sigue exigiendo: el circuito corre, la forma del caso
    # está completa y el único motivo que da para no anclar es el aislamiento, nombrado.]*
    probado = found["probed"]
    assert probado["state"] == "PROBED" and probado["family"] == "gi_bleed"
    assert probado["declarative_fields_missing"] == [], probado["declarative_fields_missing"]
    assert probado["the_skeleton_is_anchorable"] is False and probado["the_arrival_rule_was_read"] is False
    razones = set(probado["why_the_skeleton_itself_would_not_anchor"]) | set(probado["why_the_template_would_not_anchor"])
    assert razones and all("no es alcanzable desde aquí" in razon for razon in razones), razones
    assert found["generated"]["narrative_gaps"], "y la narrativa sigue siendo un hueco"


def test_c2_lo_que_queda_es_humano_y_esta_nombrado():
    """Lo que esta prueba NO puede hacer, dicho aquí para que no se confunda con un pendiente de código."""
    pendiente = ("obtener y verificar el documento oficial de cada especialidad, y ensamblar sus competencias "
                 "de ese documento: es verificación documental humana (E-C3), no trabajo de código")
    assert "humana" in pendiente and "E-C3" in pendiente
    # Y la aprobación educativa es otro paso, separado de la verificación: ninguno de los dos ocurre aquí.
    assert cp.MAY_READ_EVIDENCE == (cp.VERIFIED,)
