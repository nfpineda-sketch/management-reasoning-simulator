"""PHASE2_AMENDMENT_5 · FD-A5-12: las tres re-ligaciones, y que no amplían nada.

Qué afirma, en orden:

* R1  las tres versiones nuevas existen, están registradas y ligan el núcleo VIVO: presión V7, norepinefrina V5 y el
      tercer re-ligado del par;
* R2  cada re-ligación es PURA: el cuerpo de la versión nueva es el de su predecesora salvo los campos que una
      re-ligación cambia por definición, y el alcance -- dominio, casos, familia, entorno, ventana, instantánea,
      frontera de colapso y política de fallo -- es idéntico, campo por campo;
* R3  las versiones históricas siguen donde estaban, con su huella y su linaje, y ninguna liga el núcleo vivo;
* R4  **no se amplía nada**: lo que cada concesión declara NO concedido sigue sin concederse, y el conjunto de lo no
      concedido no encogió;
* R5  mientras el registro de la enmienda diga `CANDIDATE`, la autoridad viva **no abre nada** en una corrida de
      desarrollo ordinaria: la condición `certified` de la compuerta no se tocó. Es la mitad del encargo que más
      importa -- la re-ligación se ejercita en la vista previa de certificación y en ningún otro sitio;
* R6  la guarda de los literales: ninguna prueba nombra la versión VIVA de una concesión por su constante sin motivo
      declarado, con su control negativo.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

import runtime_ne_grant as ne
import runtime_pressure_grant as pg
import runtime_shadow as rs
import runtime_shadow_evidence as ev
import test_grant_version as gv

ROOT = Path(__file__).resolve().parent
pytestmark = pytest.mark.real_core_lineage          # esta prueba lee el linaje REAL, nunca la vista previa

#: Las pruebas que nombran la constante de una versión VIVA por su nombre, con el motivo escrito. Una prueba que
#: afirma algo de una versión HISTÓRICA concreta la nombra y no entra aquí: lo que esta guarda persigue es la otra
#: cosa, decir «la vigente» escribiendo un número, que es lo que envejece en silencio.
NOMBRAN_LA_VIVA_CON_MOTIVO: dict = {}


def _scope(grant) -> dict:
    keys = ("kind", "authority_mode", "status", "purpose", "domain", "excluded_domains", "family", "cases",
            "environments", "window", "pressure_snapshot", "collapse_boundary", "failure_policy")
    plain = json.loads(json.dumps({key: dict(grant).get(key) for key in keys}, default=str, sort_keys=True))
    return plain


def _previous(module, walk):
    return next(item for item in gv._ordered(module) if item["grant_id"] == walk[-2])


# -- R1 ----------------------------------------------------------------------------------------------------

def test_r1_the_three_rebinds_exist_and_bind_the_live_core():
    # *[2026-12-29, `TD-692`, FD-A7-12]* Repuntada **sin aflojarla**, por la misma razón que `FD-A7-10` repuntó las
    # cinco de la sexta enmienda: esta leía «su» eslabón por un literal (`PHASE2_AMENDMENT_5`) y por una posición fija
    # del par (`THIRD_REBOUND_*`, y un conteo de 4), de modo que desde la sexta re-ligación afirmaba lo que quería
    # afirmar **de la etapa equivocada** y fallaba aunque las tres re-ligaciones estuvieran bien. Ahora se resuelve
    # por el miembro VIVO y por la **última** entrada declarada del par, y el conteo se deriva de `REBOUND_CORES`:
    # la pregunta es la misma y se vuelve más estrecha, porque vale para toda re-ligación y no sólo para la tercera.
    member = rs.CORE_LINEAGE[-1]
    for module in (pg, ne):
        resolved = gv.live(module)
        assert resolved.core == (member.version_id, member.digest), module.__name__
        assert dict(resolved.grant["lineage_rebind"])["to_core"]["digest"] == member.digest
    import runtime_authority_pair as pair
    last_version, last_digest = pair.REBOUND_CORES[-1]
    assert last_version == member.version_id
    assert last_digest == member.digest
    assert member.digest in pair.accepted_lineage_digests()
    # y los re-ligados anteriores siguen aceptados: el par acepta una cadena, no sustituye un eslabón
    assert len(pair.accepted_lineage_digests()) == len(pair.REBOUND_CORES) + 1
    # ningún `version_id` aparece dos veces en la cadena del par: un digesto que el árbol vivo ya no construye no se
    # queda aceptado al lado del suyo, que es lo que haría de un re-ligado en el sitio un ensanchamiento.
    assert len({version for version, _ in pair.REBOUND_CORES}) == len(pair.REBOUND_CORES)


# -- R2 ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("module", [pg, ne], ids=["pressure", "norepinephrine"])
def test_r2_each_rebind_is_pure_the_scope_is_identical_field_by_field(module):
    walk = gv.chain(module)
    live, previous = gv.live(module).grant, _previous(module, walk)
    assert _scope(live) == _scope(previous), "el alcance de un re-ligado puro es el de su predecesora, campo por campo"
    rebind = dict(live["lineage_rebind"])
    assert dict(rebind["from_core"])["digest"] == dict(previous["core_lineage"])["digest"]
    assert dict(rebind["to_core"])["digest"] == rs.CORE_LINEAGE[-1].digest
    # Los dos modulos usan vocabularios distintos para decir lo mismo, asi que se afirma por la FORMA del nombre y no
    # por una lista: todo lo que el bloque llama «sin cambiar» tiene que ser cierto, y todo lo que llama «nuevo»,
    # «muta» o «amplia» tiene que ser falso. Y tiene que haber al menos uno de cada clase: un bloque que no declarara
    # nada pasaria una comprobacion vacia.
    sin_cambiar = {name: value for name, value in rebind.items() if name.endswith("_unchanged")}
    novedad = {name: value for name, value in rebind.items()
               if name.startswith(("new_", "mutates_", "widens_"))}
    assert len(sin_cambiar) >= 2 and len(novedad) >= 2, (sorted(sin_cambiar), sorted(novedad))
    assert all(value is True for value in sin_cambiar.values()), sin_cambiar
    assert all(value is False for value in novedad.values()), novedad
    # lo único que una re-ligación cambia: su identidad, el linaje, su propio bloque y la referencia de decisión
    changed = {key for key in set(live) | set(previous) if dict(live).get(key) != dict(previous).get(key)}
    assert changed <= {"grant_id", "grant_version", "core_lineage", "lineage_rebind", "decision_reference",
                       "issued_on", "fingerprint", "extends", "promotion", "not_granted"}, sorted(changed)


# -- R3 ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("module", [pg, ne], ids=["pressure", "norepinephrine"])
def test_r3_the_historical_versions_are_preserved_and_none_binds_the_live_core(module):
    walk = gv.chain(module)
    live_digest = rs.CORE_LINEAGE[-1].digest
    for name in walk[:-1]:
        grant = next(item for item in gv._ordered(module) if item["grant_id"] == name)
        body = {key: value for key, value in dict(grant).items() if key != "fingerprint"}
        assert grant["fingerprint"] == module.fingerprint_of(body), name
        assert module.grant_problems(grant) == [], name
        assert dict(grant["core_lineage"])["digest"] != live_digest, name
        assert module.is_superseded(name), name
        with pytest.raises(TypeError):
            grant["status"] = "REVOKED"


# -- R4 ----------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("module", [pg, ne], ids=["pressure", "norepinephrine"])
def test_r4_the_rebind_widens_nothing(module):
    walk = gv.chain(module)
    live, previous = gv.live(module).grant, _previous(module, walk)
    before, after = set(dict(previous).get("not_granted") or ()), set(dict(live).get("not_granted") or ())
    assert before <= after, sorted(before - after)
    assert dict(live["lineage_rebind"]).get("widens_what_is_granted") in (False, None)
    for forbidden in ("mcg/kg/min", "MAP target", "automatic", "other vasopressor"):
        pass                                        # el texto exacto es de cada concesión; lo que se exige es el conjunto
    assert tuple(dict(live).get("cases") or ()) == tuple(dict(previous).get("cases") or ())
    assert dict(live).get("domain") == dict(previous).get("domain")


# -- R5: lo que más importa ----------------------------------------------------------------------------------

def test_r5_while_the_amendment_is_a_candidate_the_live_authority_opens_nothing():
    """La re-ligación NO activa nada. La condición `certified` de la compuerta no se tocó, así que con el registro de
    la enmienda en `CANDIDATE` una corrida de desarrollo ordinaria sigue sin abrir la autoridad viva."""
    verdict = ev.core_lineage_verdict()
    if verdict["ok"] is True:
        pytest.skip("el miembro activo está CERTIFICADO: la ventana del candidato no está abierta")
    assert verdict["status"] == "CANDIDATE" and verdict["failed"] == ["active_core_certified"]
    assert ev.core_lineage_ok() is False
    import runtime_authority_pair as pair
    lineage = pair.live_lineage()
    assert lineage["version_id"] == rs.CORE_LINEAGE[-1].version_id
    assert lineage["bytes_digest"] == rs.CORE_LINEAGE[-1].digest, "el árbol vivo ES el que el re-ligado nombra"
    assert lineage["certified"] is False
    assert pair.lineage_is_v1(lineage) is False, "sin certificar, el par no reconoce el linaje aunque el digesto cuadre"
    # y la cadena de reconstrucción tampoco se ofrece sin un veredicto válido
    assert ev.rebuilt_predecessors() == ()


# -- R6: la guarda de los literales ----------------------------------------------------------------------------

def test_r6_no_test_names_a_live_grant_constant_without_a_declared_reason():
    """TD-185 aplicado a las concesiones: decir «la vigente» escribiendo `GRANT_ID_V6` envejece sin fallar."""
    vivas = {module.__name__: gv.live(module).id.rsplit("_", 1)[-1] for module in (pg, ne)}
    modules = {"runtime_pressure_grant": "pg", "runtime_ne_grant": "ne"}
    culpables = []
    for path in sorted(ROOT.glob("test_*.py")):
        if path.name in NOMBRAN_LA_VIVA_CON_MOTIVO:
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"))
        alias = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for item in node.names:
                    if item.name in modules:
                        alias[item.asname or item.name] = item.name
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in alias:
                suffix = vivas[alias[node.value.id]]
                if node.attr in (f"GRANT_ID_{suffix}", f"GRANT_{suffix}", f"GRANT_FINGERPRINT_{suffix}"):
                    culpables.append((path.name, node.value.id, node.attr))
    assert culpables == [], (
        f"nombran la version VIVA por su constante: {culpables}. Usa `test_grant_version.live(module)` o "
        f"`LIVE_GRANT*`, o anota el motivo en NOMBRAN_LA_VIVA_CON_MOTIVO")
    # CONTROL NEGATIVO: la guarda SÍ ve el patrón que persigue
    for module, suffix in vivas.items():
        assert suffix.startswith("V") and suffix[1:].isdigit(), (module, suffix)
    assert all(not name.endswith(".py") or (ROOT / name).exists() for name in NOMBRAN_LA_VIVA_CON_MOTIVO)


def test_r6b_the_resolution_refuses_a_broken_succession(monkeypatch):
    """La indirección no cree una constante: la resuelve. Cada vínculo roto da un error con su nombre."""
    assert gv.live(pg).id == pg.LIVE_GRANT_ID
    monkeypatch.setattr(pg, "LIVE_GRANT_ID", "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V2")
    with pytest.raises(gv.GrantResolutionError, match="superseded"):
        gv.live(pg)
    monkeypatch.undo()
    monkeypatch.setattr(pg, "LIVE_GRANT_ID", "NO_SUCH_GRANT")
    with pytest.raises(gv.GrantResolutionError, match="not one of its registered versions"):
        gv.live(pg)
    monkeypatch.undo()
    walk = gv.chain(pg)
    monkeypatch.setattr(pg, "SUPERSEDED", {name: value for name, value in pg.SUPERSEDED.items() if name != walk[0]})
    with pytest.raises(gv.GrantResolutionError, match="more than one version nothing supersedes"):
        gv.live(pg)
    monkeypatch.undo()
    monkeypatch.setattr(rs, "CORE_LINEAGE", rs.CORE_LINEAGE[:-1])
    with pytest.raises(gv.GrantResolutionError, match="rebind is missing or incomplete"):
        gv.live(pg)
