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

import runtime_authority as ra
import runtime_pressure_grant as g
import runtime_shadow as rs

#: La configuración de desarrollo con los **nombres reales** de las variables que `runtime_authority` lee.
DEVELOPMENT_ENVIRON = {
    "MRS_PHASE3_AUTHORITY": "on",
    "MRS_PHASE3_AUTHORITY_ENVIRONMENT": "development",
    "MRS_PHASE3_AUTHORITY_SNAPSHOT": "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1",
}


def _gate():
    return ra.gate(None, environ=DEVELOPMENT_ENVIRON, case_id="gi_bleed_57m", family="gi_bleed", unsupported=())


def test_a1_la_compuerta_no_concede_y_una_de_las_razones_es_el_linaje_candidato():
    gate = _gate()
    assert gate.granted is False
    failing = {name for name, holds in gate.conditions.items() if not holds}
    assert "phase2_digest" in failing, gate.conditions
    assert any("is not a certified member of the core lineage" in str(r) for r in gate.reasons), gate.reasons
    assert any("CANDIDATE" in str(r) and "active_core_certified" in str(r) for r in gate.reasons), gate.reasons


def test_a2_la_concesion_si_esta_re_ligada_correctamente_a_la_septima():
    """Re-ligar se hizo bien: el alcance está atado al núcleo nuevo. Lo que no arregla es la certificación."""
    grant = g.LIVE_GRANT
    assert grant["grant_id"] == "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V12"
    assert grant["core_lineage"]["version_id"] == "PHASE2_AMENDMENT_7"
    assert grant["status"] == "ACTIVE_FOR_DEVELOPMENT_EXPERIMENT"
    assert grant["cases"] == ("gi_bleed_57m", "gi_bleed_72f")
    assert grant["lineage_rebind"]["kind"] == "LINEAGE_REBIND_ONLY"
    assert grant["lineage_rebind"]["new_authority"] is False


def test_a3_el_linaje_activo_es_candidato():
    assert rs.CORE_LINEAGE[-1].version_id == "PHASE2_AMENDMENT_7"


def test_b1_la_condicion_del_linaje_no_se_arregla_con_configuracion():
    """Ninguna variable de entorno la mueve: sólo certificar. Se comprueba añadiendo cuanta configuración se
    quiera y viendo que `phase2_digest` sigue fallando."""
    generous = dict(DEVELOPMENT_ENVIRON)
    generous.update({"MRS_PHASE3_COMMON_CORE": "on", "MRS_PHASE3_DEV_AUTHORITY": "on",
                     "MRS_COMMON_CORE_AUTHORITY": "on", "MRS_ENV": "development"})
    gate = ra.gate(None, environ=generous, case_id="gi_bleed_57m", family="gi_bleed", unsupported=())
    assert gate.conditions["phase2_digest"] is False
    assert gate.granted is False


def test_b2_el_punto_1_es_precondicion_del_punto_2():
    """Mientras la séptima siga candidata, **ningún** caso se sostiene en el núcleo con autoridad: ni los dos de
    GI, que son los únicos que la concesión nombra."""
    for case_id in g.LIVE_GRANT["cases"]:
        gate = ra.gate(None, environ=DEVELOPMENT_ENVIRON, case_id=case_id, family="gi_bleed", unsupported=())
        assert gate.granted is False, case_id
        assert gate.conditions["phase2_digest"] is False, case_id


def test_c1_esta_linea_no_enciende_nada():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
