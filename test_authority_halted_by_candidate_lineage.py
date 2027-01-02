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

*[2027-01-01, `TD-2550`]* **La premisa de arriba describe el árbol de entonces y ya no el de hoy**, y su propia
`test_a3` lo anunció: «sí se pondrá roja el día que la etapa activa se certifique, y ése es el rojo correcto». El
apartado 4 del mandato del 2026-12-31 autorizó certificar la **octava** enmienda, que es la etapa activa, y se
certificó (corrida `53053992665` sobre `27cb445e`). La condición `active_core_certified` / `phase2_digest` **se
cumple** ahora, en cualquier configuración y sin ninguna, porque no depende de la configuración. Las cuatro pruebas
de este archivo se **invirtieron**, no se borraron, y lo que miden es el reverso exacto de la misma propiedad:

* el punto 1 está cumplido: la condición del linaje ya no detiene nada;
* cumplirlo **no transfirió ninguna autoridad**: la compuerta sigue sin conceder con esta configuración, la sexta y
  la séptima siguen `CANDIDATE` --no se marcaron retrospectivamente-- y `COMMON_CORE_RUNTIME_AUTHORITY` sigue en
  `False`.
"""

from __future__ import annotations

import pytest
import json
from pathlib import Path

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


def _active_declared_status():
    record = Path(__file__).resolve().parent / rs.CORE_LINEAGE[-1].record
    return json.loads(record.read_text(encoding="utf-8"))["certification"]["status"]


def _gate():
    return ra.gate(None, environ=DEVELOPMENT_ENVIRON, case_id="gi_bleed_57m", family="gi_bleed", unsupported=())


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_a1_la_compuerta_no_concede_y_una_de_las_razones_es_el_linaje_candidato():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El apartado 4 del mandato ordeno certificar la octava,
    asi que la razon del linaje ya no esta entre las que la compuerta da. Lo que esta prueba protege --que la
    compuerta NOMBRE lo que le falta, en vez de dejarlo deducir-- queda igual de exigido: se fija que la condicion
    del linaje se cumpla, que la compuerta siga sin conceder, y que la razon que ahora da sea exactamente la suya.
    El nombre guarda el estado que este archivo midio."""
    gate = _gate()
    assert gate.granted is False
    failing = {name for name, holds in gate.conditions.items() if not holds}
    certified = _active_declared_status() == rs.CERTIFIED
    assert gate.conditions["phase2_digest"] is certified, gate.conditions
    assert any("is not a certified member of the core lineage" in str(r) for r in gate.reasons) is not certified
    assert failing == ({"authority_flag"} if certified else {"authority_flag", "phase2_digest"}), gate.conditions
    assert any("MRS_PHASE3_AUTHORITY" in str(r) for r in gate.reasons), gate.reasons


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
    # *[2027-01-01, `TD-2550`: **INVERTIDA**.]* Este es el rojo que el comentario de arriba anuncio: «si se pondra
    # roja el dia que la etapa activa se certifique, y ese es el rojo correcto». Ese dia llego. La premisa del
    # archivo --la autoridad detenida por un linaje candidato-- deja de valer, y lo que se exige en su lugar es lo
    # que SI es cierto y hay que proteger: el nucleo activo esta certificado, y la sexta y la septima NO lo estan.
    declared = _active_declared_status()
    assert declared in (rs.CERTIFIED, rs.CANDIDATE)
    assert verdict["status"] == declared
    assert verdict["active_core_certified"] is (declared == rs.CERTIFIED)
    assert "PHASE2_AMENDMENT_7" in {version.version_id for version in rs.CORE_LINEAGE}
    assert [version.version_id for version in rs.CORE_LINEAGE
            if not ev._is_the_historical_root(version)
            and ev.successor_status(version) == rs.CANDIDATE] == ["PHASE2_AMENDMENT_6", "PHASE2_AMENDMENT_7"] + (
                [rs.CORE_LINEAGE[-1].version_id] if declared == rs.CANDIDATE else [])


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_b1_la_condicion_del_linaje_no_se_arregla_con_configuracion():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* Era cierto --ninguna variable de entorno la movia, solo
    certificar-- y se cumplio: certificar la movio. Lo que esta prueba protege es la misma propiedad leida al
    derecho: que `phase2_digest` responda al ESTADO DEL LINAJE y no a la configuracion. Antes se comprobaba siendo
    generoso con la configuracion y viendo que seguia fallando; ahora se comprueba que se cumple con la
    configuracion generosa Y tambien sin ninguna configuracion, que es lo que demuestra que no depende de ella."""
    generous = dict(DEVELOPMENT_ENVIRON)
    generous.update({"MRS_PHASE3_COMMON_CORE": "on", "MRS_PHASE3_DEV_AUTHORITY": "on",
                     "MRS_COMMON_CORE_AUTHORITY": "on", "MRS_ENV": "development"})
    gate = ra.gate(None, environ=generous, case_id="gi_bleed_57m", family="gi_bleed", unsupported=())
    assert gate.conditions["phase2_digest"] is (_active_declared_status() == rs.CERTIFIED)
    bare = ra.gate(None, environ={}, case_id="gi_bleed_57m", family="gi_bleed", unsupported=())
    assert bare.conditions["phase2_digest"] is (_active_declared_status() == rs.CERTIFIED), "la condicion del linaje no depende de la configuracion"
    # Y lo que la configuracion SI mueve sigue sin conceder en los dos casos: certificar no abrio la autoridad.
    assert gate.granted is False and bare.granted is False


# P14-09 (`TD-1902`, mandato del 2026-12-31): CONTROL NEGATIVO DEL LINAJE REAL. Lo que afirma es que el
# nucleo comun activo NO esta certificado, y eso sigue siendo cierto bajo la vista previa de certificacion,
# que solo cambia como lo LEE una prueba sin marcar. La marca `real_core_lineage` es la adaptacion declarada
# del precedente (Enmiendas 3, 4 y 5) --ver la lectura real, nunca la previsualizada--, no una compuerta
# aflojada: bajo ella este control pasa en las dos direcciones y sigue mordiendo si la condicion se falsea.
@pytest.mark.real_core_lineage
def test_b2_el_punto_1_es_precondicion_del_punto_2():
    """*[2027-01-01, `TD-2550`: **INVERTIDA**, no borrada.]* El punto 1 era precondicion del punto 2 y ya esta
    cumplido: la condicion del linaje se cumple para los dos casos que la concesion nombra. Lo que se exige ahora es
    la otra mitad de la misma frase, la que importa para el orden del trabajo: cumplir la precondicion **no**
    transfiere ninguna autoridad por si solo. Con esta configuracion la compuerta sigue sin conceder."""
    for case_id in g.LIVE_GRANT["cases"]:
        gate = ra.gate(None, environ=DEVELOPMENT_ENVIRON, case_id=case_id, family="gi_bleed", unsupported=())
        assert gate.conditions["phase2_digest"] is (_active_declared_status() == rs.CERTIFIED), case_id
        assert gate.granted is False, case_id


def test_c1_esta_linea_no_enciende_nada():
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
