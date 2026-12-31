"""La autoridad viva de desarrollo de presión de GI está **detenida**, y re-ligar la concesión no bastó.

Punto 2 del mandato nocturno del 2026-12-29 («Tenemos 25 de 31 casos ejecutables sobre el núcleo, pero solamente
dos con autoridad parcial»). Medido: **esos dos no la tienen ahora mismo.**

La condición que falla no es de configuración y no se arregla con una variable de entorno: `active_core_certified`
exige que el núcleo común activo sea un **miembro certificado** del linaje, y `PHASE2_AMENDMENT_7` es
**`CANDIDATE`**. Las re-ligaciones de las concesiones (presión **V11**, norepinefrina **V9**, quinta re-ligación
del par) ataron correctamente el alcance al núcleo nuevo, pero **no tocan —ni pueden tocar— esa condición**.

**Consecuencia para el orden del trabajo:** el punto 1 del mandato (certificar) es **precondición** del punto 2
(transferir autoridad), no una línea paralela. Mientras la séptima siga candidata, ningún caso del banco se
sostiene en el núcleo con autoridad, ni siquiera parcialmente.
"""

from __future__ import annotations

import pytest

import runtime_authority as ra
import runtime_pressure_grant as g
import runtime_shadow as rs
import runtime_shadow_evidence as ev

#: La configuración de desarrollo con los **nombres reales** de las variables que `runtime_authority` lee.
DEVELOPMENT_ENVIRON = {
    "MRS_PHASE3_AUTHORITY": "on",
    "MRS_PHASE3_AUTHORITY_ENVIRONMENT": "development",
    "MRS_PHASE3_AUTHORITY_SNAPSHOT": "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1",
}


def _gate():
    return ra.gate(None, environ=DEVELOPMENT_ENVIRON, case_id="gi_bleed_57m", family="gi_bleed", unsupported=())


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_a1_la_compuerta_no_concede_y_una_de_las_razones_es_el_linaje_candidato():
    gate = _gate()
    assert gate.granted is False
    failing = {name for name, holds in gate.conditions.items() if not holds}
    assert "phase2_digest" in failing, gate.conditions
    assert any("is not a certified member of the core lineage" in str(r) for r in gate.reasons), gate.reasons
    assert any("CANDIDATE" in str(r) and "active_core_certified" in str(r) for r in gate.reasons), gate.reasons


def test_a2_la_concesion_si_esta_re_ligada_correctamente_al_nucleo_activo():
    """Re-ligar se hizo bien: el alcance está atado al núcleo nuevo. Lo que no arregla es la certificación.

    *[`TD-1050`, 2026-12-31: antes esto fijaba `grant_id == "...GRANT_V13"` y
    `core_lineage.version_id == "PHASE2_AMENDMENT_7"`. Las dos eran pines al **miembro más nuevo** del linaje y a la
    re-ligación de ese día, y las dos envejecieron solas al abrirse la Enmienda 8 (`...GRANT_V14`,
    `PHASE2_AMENDMENT_8`), **sin** que la concesión, su alcance ni su clase de re-ligación cambiaran. Es la forma que
    `TD-1000` ya midió. Lo que hay que proteger no es CUÁL es la re-ligación más reciente, sino que la concesión viva
    sea la que el registro declara viva y que el núcleo que nombra **esté en** `CORE_LINEAGE` con el digesto que ese
    miembro declara, que es lo que la décima condición de la compuerta exige. La condición `certified` se evalúa
    aparte, en la compuerta, y esta prueba no la toca.]*
    """
    grant = g.LIVE_GRANT
    assert grant["grant_id"] == g.LIVE_GRANT_ID
    miembros = {version.version_id: version.digest for version in rs.CORE_LINEAGE}
    assert grant["core_lineage"]["version_id"] in miembros, grant["core_lineage"]
    assert grant["core_lineage"]["digest"] == miembros[grant["core_lineage"]["version_id"]]
    assert grant["status"] == "ACTIVE_FOR_DEVELOPMENT_EXPERIMENT"
    assert grant["cases"] == ("gi_bleed_57m", "gi_bleed_72f")
    assert grant["lineage_rebind"]["kind"] == "LINEAGE_REBIND_ONLY"
    assert grant["lineage_rebind"]["new_authority"] is False


@pytest.mark.real_core_lineage
def test_a3_el_linaje_activo_es_candidato():
    """*[`TD-1050`, 2026-12-31: antes esto era `rs.CORE_LINEAGE[-1].version_id == "PHASE2_AMENDMENT_7"`, otro pin al
    miembro más nuevo, roto por la Enmienda 8 sin que la afirmación del título dejara de ser cierta. Lo que el título
    dice --y lo único que el resto del archivo necesita-- es que el núcleo **activo** está **candidato**, así que es
    eso lo que se comprueba, sobre el estado REAL (marca `real_core_lineage`, porque la vista previa de certificación
    hace leer `CERTIFIED` justamente esa versión). No envejece al abrirse una etapa nueva, que nace candidata; sí se
    pondrá roja el día que la etapa activa se certifique, y ése es el rojo correcto: la premisa entera de este archivo
    --la autoridad detenida por un linaje candidato-- deja de valer ese día. La etapa sobre la que se midió, la
    séptima, sigue comprobada **como miembro** del linaje.]*"""
    verdict = ev.core_lineage_verdict()
    assert verdict["active_core"] == rs.CORE_LINEAGE[-1].version_id
    assert verdict["status"] == rs.CANDIDATE
    assert verdict["active_core_certified"] is False
    assert "PHASE2_AMENDMENT_7" in {version.version_id for version in rs.CORE_LINEAGE}


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_b1_la_condicion_del_linaje_no_se_arregla_con_configuracion():
    """Ninguna variable de entorno la mueve: sólo certificar. Se comprueba añadiendo cuanta configuración se
    quiera y viendo que `phase2_digest` sigue fallando."""
    generous = dict(DEVELOPMENT_ENVIRON)
    generous.update({"MRS_PHASE3_COMMON_CORE": "on", "MRS_PHASE3_DEV_AUTHORITY": "on",
                     "MRS_COMMON_CORE_AUTHORITY": "on", "MRS_ENV": "development"})
    gate = ra.gate(None, environ=generous, case_id="gi_bleed_57m", family="gi_bleed", unsupported=())
    assert gate.conditions["phase2_digest"] is False
    assert gate.granted is False


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_b2_el_punto_1_es_precondicion_del_punto_2():
    """Mientras la séptima siga candidata, **ningún** caso se sostiene en el núcleo con autoridad: ni los dos de
    GI, que son los únicos que la concesión nombra."""
    for case_id in g.LIVE_GRANT["cases"]:
        gate = ra.gate(None, environ=DEVELOPMENT_ENVIRON, case_id=case_id, family="gi_bleed", unsupported=())
        assert gate.granted is False, case_id
        assert gate.conditions["phase2_digest"] is False, case_id


def test_c1_esta_linea_no_enciende_nada():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
