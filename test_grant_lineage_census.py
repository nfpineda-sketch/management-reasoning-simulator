"""`TD-1600` · **Toda** concesión del árbol nombra el miembro ACTIVO del linaje, medido por la regla y no por una lista.

POR QUÉ EXISTE, y qué se midió para escribirlo. Al abrirse la **Enmienda 8** del núcleo común se re-ligaron tres de las
cuatro concesiones de autoridad —presión (V14), norepinefrina (V12) y el par (sexta re-ligación)— y la **cuarta no**: la
concesión de desarrollo del relleno capilar seguía nombrando `PHASE2_AMENDMENT_7` con el digesto `091a6445…`, que es el
miembro que la concesión de presión nombraba en su **versión 11**. Medido sobre el historial del árbol, no fue una
omisión sino **tres**: la concesión se emitió el 2026-12-29 a las 19:42 nombrando el miembro que entonces era el activo,
y después cruzó sin re-ligarse el candidato reparado de la séptima (`a6c97f4b…`), la composición de la puerta del
listado histórico (`b941a298…`) y la octava enmienda (`ddb54618…`).

**EL DEFECTO DE FONDO NO ES LA OMISIÓN: ES QUE NADA LA ENUMERABA.** La regla que la habría detectado **ya existe** en
este repositorio desde `TD-185`: `test_grant_version.live(module)` resuelve la versión vigente de un módulo de
concesión y comprueba cinco vínculos, el quinto de los cuales es exactamente «liga el núcleo VIVO: el `version_id` y el
digesto del último miembro de `runtime_shadow.CORE_LINEAGE`». Esa regla nunca se aplicó a esta concesión porque su
**único** llamador, `test_physiology_provenance.published_grants()`, enumera **dos** módulos escritos a mano. Y la
concesión no podía detectarlo por sí sola: su propio `grant_problems` compara el linaje contra `spec["core"]`, que sale
de las constantes de su propio módulo, así que un puntero obsoleto es **invisible desde dentro de la concesión**.

QUÉ HACE ESTE ARNÉS. Descubre los módulos de concesión **por su forma** —un módulo que publica `LIVE_GRANT_ID` y un
registro de versiones— sobre el enumerador único del árbol, y le aplica a cada uno la regla que ya existía. Añadir una
quinta concesión no pide tocar ninguna lista: si nace o se queda atrás, este arnés se pone rojo. También mide los
**pines del registro de dominios** de la capa de autoridad, que son literales a propósito —ningún módulo raíz de la
aplicación puede importar el módulo que publica la concesión del relleno— y que por eso envejecen solos: uno de ellos,
el de la presión, estaba **dos re-ligaciones atrás** (`..._V12` cuando el vigente era el `..._V14`) y nada fallaba,
porque el dominio de presión no toma adaptador y ese identificador no se lee en ninguna ruta viva.

QUÉ **NO** HACE. No concede nada, no activa nada, no certifica nada y no toca la condición `certified` de la compuerta:
comprueba que la concesión nombra **al miembro activo**, que es una cuestión de linaje, no de certificación. Con la
octava enmienda en `CANDIDATE` la compuerta sigue negándose por `phase2_digest`, y este arnés lo comprueba.
"""
from __future__ import annotations

import ast
import importlib
import pathlib
import types

import pytest

import runtime_authority as ra
import runtime_shadow as rs
import test_grant_version as gv
import test_tree_sources as tree

ROOT = tree.ROOT

#: Lo que un módulo tiene que publicar para SER un módulo de concesión. No es una lista de nombres de módulo: es la
#: forma que `test_grant_version.live()` sabe resolver, y por eso descubrir por ella no puede dejar fuera a ninguno.
GRANT_MODULE_SHAPE = ("LIVE_GRANT_ID", ("REGISTERED_GRANTS", "REGISTERED_NE_GRANTS"))
#: Directorios que no se barren: el núcleo común y el corpus de validación no publican concesiones y están congelados.
NOT_SEARCHED = ("clinical_core", "validation")


def _module_name(relative) -> str:
    """El nombre importable de un archivo del árbol, desde su ruta YA relativa a la raíz."""
    return ".".join(pathlib.Path(relative).with_suffix("").parts)


def grant_modules() -> tuple:
    """Cada módulo del árbol que publica una concesión, descubierto por su FORMA y no por su nombre.

    Se lee con AST antes de importar nada: un archivo que no asigna `LIVE_GRANT_ID` en su cuerpo no se importa, de
    modo que el barrido no ejecuta código por el hecho de barrer.
    """
    found = []
    for path in tree.python_files(ROOT):
        relative = path.relative_to(ROOT)
        if relative.name.startswith("test_") or any(part in NOT_SEARCHED for part in relative.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        if "LIVE_GRANT_ID" not in text or "core_lineage" not in text:
            continue
        try:
            body = ast.parse(text).body
        except SyntaxError:                                         # un archivo que no parsea no publica nada
            continue
        assigned = set()
        for node in body:                                           # SÓLO el cuerpo del módulo, no lo anidado
            if isinstance(node, ast.Assign):
                assigned |= {target.id for target in node.targets if isinstance(target, ast.Name)}
            elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
                assigned.add(node.target.id)
        if GRANT_MODULE_SHAPE[0] in assigned and set(GRANT_MODULE_SHAPE[1]) & assigned:
            found.append((str(relative), _module_name(relative)))
    return tuple(sorted(found))


def census() -> dict:
    """La lectura: cada módulo de concesión descubierto, con la versión viva que resuelve y el linaje que nombra."""
    member = rs.CORE_LINEAGE[-1]
    rows, problems = [], []
    for relative, name in grant_modules():
        module = importlib.import_module(name)
        try:
            resolved = gv.live(module)
            rows.append({"module": relative, "live_grant_id": resolved.id, "version": resolved.version,
                         "status": str(dict(resolved.grant).get("status")),
                         "core": list(resolved.core), "superseded": list(resolved.superseded),
                         "names_the_active_member": tuple(resolved.core) == (member.version_id, member.digest)})
        except gv.GrantResolutionError as error:
            rows.append({"module": relative, "live_grant_id": getattr(module, "LIVE_GRANT_ID", None),
                         "version": None, "status": None, "core": None, "superseded": None,
                         "names_the_active_member": False})
            problems.append(f"{relative}: {error}")
    return {"active_member": [member.version_id, member.digest], "rows": rows, "problems": problems,
            "modules": [row["module"] for row in rows],
            "live_grant_ids": sorted(str(row["live_grant_id"]) for row in rows),
            "superseded_grant_ids": sorted({name for row in rows for name in (row["superseded"] or ())})}


def what_this_census_does_not_do() -> tuple:
    return ("no concede ni activa ninguna autoridad: comprueba a quién NOMBRA cada concesión, no qué abre",
            "no certifica ningún miembro del linaje y no toca la condición `certified` de la compuerta",
            "no edita ninguna concesión: una versión que haya derivado la rechaza su propio guardián de importación",
            "no satisface ninguna condición de activación de ninguna concesión",
            "no decide nada clínico ni docente: nombrar el miembro activo es linaje, no fisiología")


# == A · el descubrimiento: por la regla, y no vacío ===============================================================
def test_a1_the_sweep_is_not_empty_and_finds_every_module_that_publishes_a_grant():
    """Una guarda que barre y no encuentra nada pasa sin medir. Se exige que encuentre, y que encuentre por forma."""
    found = grant_modules()
    assert found, "el barrido del árbol no encontró ningún módulo de concesión: no está midiendo nada"
    names = {relative for relative, _ in found}
    # Los tres que el árbol tiene hoy. No es la lista que define el censo —el censo lo define la forma— sino la
    # comprobación de que la forma los alcanza a los tres, incluido el que se quedó atrás tres re-ligaciones.
    assert {"runtime_pressure_grant.py", "runtime_ne_grant.py", "perfusion_view/grant.py"} <= names, sorted(names)


def test_a2_every_discovered_grant_names_the_active_lineage_member():
    """**La guarda.** Una concesión que nombre un miembro que no es el activo pone esto rojo, sea cual sea."""
    found = census()
    assert found["problems"] == [], found["problems"]
    for row in found["rows"]:
        assert row["names_the_active_member"] is True, row
        assert row["core"] == found["active_member"], row


def test_a3_the_active_member_is_read_from_the_lineage_and_not_from_a_constant():
    found = census()
    member = rs.CORE_LINEAGE[-1]
    assert found["active_member"] == [member.version_id, member.digest]
    assert (member.version_id, member.digest) in {(item.version_id, item.digest) for item in rs.CORE_LINEAGE}


# == B · los controles positivos: la regla muerde, y habría mordido ================================================
def _fake_module(core, *, live_id="G_V2", superseded=("G_V1",)) -> types.SimpleNamespace:
    """Un módulo de concesión de mentira, con el linaje que se le diga. No es importable y no abre nada."""
    body = {"grant_id": live_id, "grant_version": 2, "fingerprint": "f", "core_lineage": {"version_id": core[0],
                                                                                         "digest": core[1]}}
    older = {"grant_id": "G_V1", "grant_version": 1, "fingerprint": "e",
             "core_lineage": {"version_id": "OLD", "digest": "d"}}
    return types.SimpleNamespace(
        __name__="fake_grant_module", REGISTERED_GRANTS=(older, body), LIVE_GRANT_ID=live_id, LIVE_GRANT=body,
        LIVE_GRANT_FINGERPRINT="f", SUPERSEDED={name: {"by": live_id} for name in superseded},
        _SPECS={live_id: {"fingerprint": "f"}, "G_V1": {"fingerprint": "e"}})


def test_b1_a_grant_that_names_a_member_that_is_not_the_active_one_is_refused_by_name():
    member = rs.CORE_LINEAGE[-1]
    stale = rs.CORE_LINEAGE[-2]
    with pytest.raises(gv.GrantResolutionError) as refusal:
        gv.live(_fake_module((stale.version_id, stale.digest)))
    assert "the rebind is missing or incomplete" in str(refusal.value)
    assert stale.version_id in str(refusal.value) and member.version_id in str(refusal.value)
    # Y con el miembro activo la misma regla resuelve: el control mide la condición, no una excepción cualquiera.
    assert gv.live(_fake_module((member.version_id, member.digest))).id == "G_V2"


def test_b2_the_same_digest_of_another_member_is_not_enough_and_neither_is_the_same_name():
    member = rs.CORE_LINEAGE[-1]
    for core in ((member.version_id, rs.CORE_LINEAGE[-2].digest), (rs.CORE_LINEAGE[-2].version_id, member.digest)):
        with pytest.raises(gv.GrantResolutionError):
            gv.live(_fake_module(core))


def test_b3_the_rule_would_have_caught_the_perfusion_omission_measured_on_its_own_version_1():
    """Lo que se afirma del pasado, medido: la versión 1 **registrada** no habría resuelto, y la 2 sí.

    No se reconstruye nada a mano: se toma la versión 1 tal como sigue registrada en el propio módulo —byte a byte la
    que era— y se le pregunta a la misma regla que ya existía.
    """
    import perfusion_view.grant as perfusion
    before = types.SimpleNamespace(
        __name__="perfusion_view.grant (como estaba antes del re-ligado)",
        REGISTERED_GRANTS=(perfusion.GRANT,), LIVE_GRANT_ID=perfusion.GRANT_ID, LIVE_GRANT=perfusion.GRANT,
        LIVE_GRANT_FINGERPRINT=perfusion.GRANT_FINGERPRINT, SUPERSEDED={},
        _SPECS={perfusion.GRANT_ID: {"fingerprint": perfusion.GRANT_FINGERPRINT}})
    with pytest.raises(gv.GrantResolutionError) as refusal:
        gv.live(before)
    assert "the rebind is missing or incomplete" in str(refusal.value)
    assert perfusion.CORE_VERSION in str(refusal.value), "nombra el miembro que la versión 1 ligaba"
    # Y hoy resuelve, por la versión 2, que es un re-ligado puro de linaje de aquélla.
    resolved = gv.live(perfusion)
    assert resolved.id == perfusion.LIVE_GRANT_ID != perfusion.GRANT_ID
    assert resolved.superseded == list(gv.chain(perfusion)[:-1])
    assert perfusion.GRANT_ID in resolved.superseded


def test_b4_a_rebind_left_half_done_is_refused_too():
    """Las otras formas de re-ligar a medias que la regla ya rechazaba, comprobadas sobre material de mentira."""
    member = (rs.CORE_LINEAGE[-1].version_id, rs.CORE_LINEAGE[-1].digest)
    with pytest.raises(gv.GrantResolutionError) as nothing_superseded:   # dos versiones que nadie supera
        gv.live(_fake_module(member, superseded=()))
    assert "more than one version nothing supersedes" in str(nothing_superseded.value)
    unregistered = _fake_module(member)                                  # la viva no está registrada
    unregistered.LIVE_GRANT_ID = "G_V9"
    with pytest.raises(gv.GrantResolutionError) as not_registered:
        gv.live(unregistered)
    assert "not one of its registered versions" in str(not_registered.value)


# == C · la enumeración escrita a mano, medida ======================================================================
def test_c1_the_hand_written_enumeration_covers_two_of_the_three_and_the_difference_is_declared():
    """El sitio que enumeraba «las concesiones» a mano, y por qué la que falta **no** se añade ahí.

    `published_grants()` publica las concesiones que son una autoridad de desarrollo **viva**, y su salida valida
    testigos: un testigo que nombrara una concesión de esa lista certifica una lectura de su dominio. Meter ahí una
    concesión `PREPARED_NOT_ACTIVE` haría exactamente lo que este encargo no puede hacer —abrir algo—, así que la
    diferencia se **mide y se declara** en vez de cerrarse: tiene que ser exactamente el conjunto de los módulos cuya
    concesión viva no está activa.
    """
    import test_physiology_provenance as provenance
    published = set(provenance.published_grants())
    found = census()
    live_ids = set(found["live_grant_ids"])
    assert published < live_ids, (sorted(published), sorted(live_ids))
    missing = live_ids - published
    for row in found["rows"]:
        if str(row["live_grant_id"]) in missing:
            assert str(row["status"]).startswith("PREPARED_NOT_ACTIVE"), row
        else:
            assert row["status"] == "ACTIVE_FOR_DEVELOPMENT_EXPERIMENT", row


def test_c2_the_domain_registry_pins_the_live_version_and_never_a_superseded_one():
    """Los pines literales de la capa de autoridad, medidos contra lo que los módulos declaran vivo.

    Son literales a propósito: ningún módulo raíz de la aplicación puede importar el módulo que publica la concesión
    del relleno, así que el pin no se puede resolver ahí. Lo que sí se puede es medirlo desde fuera, y es lo que falta
    aquí: `GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V12` estuvo pinado dos re-ligaciones después de dejar de ser la
    versión viva, y nada se puso rojo.
    """
    found = census()
    live_ids, superseded = set(found["live_grant_ids"]), set(found["superseded_grant_ids"])
    assert live_ids and superseded and not (live_ids & superseded)
    for name, spec in ra.AUTHORITY_DOMAINS.items():
        assert spec.grant_id not in superseded, (name, spec.grant_id, "pina una versión superada")
        assert spec.grant_id in live_ids, (name, spec.grant_id, sorted(live_ids))


def test_c3_the_registered_adapter_of_a_domain_names_the_same_live_version():
    """Y el pin muerde: un adaptador que nombre otra versión no se registra."""
    import perfusion_authority.adapter as adapter
    assert adapter.GRANT_ID == ra.AUTHORITY_DOMAINS[adapter.DOMAIN_ID].grant_id
    import perfusion_view.grant as perfusion
    assert adapter.GRANT_ID == perfusion.LIVE_GRANT_ID != perfusion.GRANT_ID

    class _Superseded:                                              # la versión anterior, que ya no abre nada
        DOMAIN_ID = adapter.DOMAIN_ID
        GRANT_ID = perfusion.GRANT_ID

    try:
        with pytest.raises(ra.AuthorityDomainRefused):
            ra.register_domain_adapter(adapter.DOMAIN_ID, _Superseded)
        assert ra.domain_adapter(perfusion.DOMAIN) is None
    finally:
        ra.clear_domain_adapters()


def test_c4_the_pair_is_not_a_grant_registry_and_is_measured_by_its_own_rule():
    """El cuarto titular de linaje. No publica un registro de concesiones, así que el censo no lo alcanza por forma:
    lo que se le exige es que el miembro ACTIVO esté entre los núcleos a los que se re-ligó (`TD-1603`)."""
    import runtime_authority_pair as pair
    member = rs.CORE_LINEAGE[-1]
    assert (member.version_id, member.digest) in {tuple(item) for item in pair.REBOUND_CORES}
    assert getattr(pair, "LIVE_GRANT_ID", None) is None, "si algún día publica un registro, el censo lo alcanzará"


# == D · el sobre: re-ligar no abrió nada ==========================================================================
def test_d1_nothing_of_this_harness_opens_anything():
    import perfusion_view.grant as perfusion
    assert rs.COMMON_CORE_RUNTIME_AUTHORITY is False
    assert ra.AUTHORITY_DOMAINS["perfusion"].live is False
    assert str(dict(perfusion.LIVE_GRANT)["status"]).startswith("PREPARED_NOT_ACTIVE")
    assert len(perfusion.activation_problems()) == 8
    ok, why = perfusion.permits(case_id=perfusion.CASES[0], environment=perfusion.ENVIRONMENTS[0],
                                family=perfusion.FAMILY, domain=perfusion.DOMAIN,
                                snapshot_id=perfusion.PERFUSION_SNAPSHOT_UNSET,
                                lineage={"version_id": perfusion.LIVE_CORE_VERSION,
                                         "digest": perfusion.LIVE_CORE_DIGEST})
    assert ok is False and why
    assert len(what_this_census_does_not_do()) == 5


def test_d2_the_gate_still_refuses_the_candidate_lineage_for_every_registered_domain():
    """Re-ligar no toca la condición `certified`. Se lee el veredicto de la compuerta, no una constante."""
    verdict = dict(ra.lineage_verdict())
    assert verdict["active_core"] == rs.CORE_LINEAGE[-1].version_id
    environ = {"MRS_PHASE3_AUTHORITY": "on", "MRS_PHASE3_AUTHORITY_ENVIRONMENT": "development",
               "MRS_PHASE3_AUTHORITY_SNAPSHOT": "GI_JOINT_PRESSURE_DEVELOPMENT_SNAPSHOT_V1"}
    for spec in ra.AUTHORITY_DOMAINS.values():
        decision = ra.gate(environ=environ, unsupported=(), domain=tuple(spec.fields), family="gi_bleed",
                           case_id="gi_bleed_57m")
        assert decision.granted is False, spec.domain_id
        assert decision.conditions["phase2_digest"] is bool(verdict["ok"]), spec.domain_id


def test_d3_every_registered_version_of_every_grant_is_still_the_body_its_module_pins():
    """Ninguna versión anterior se mutó: cada cuerpo registrado sigue casando con su propia huella fijada."""
    for relative, name in grant_modules():
        module = importlib.import_module(name)
        registry = getattr(module, "REGISTERED_GRANTS", None) or module.REGISTERED_NE_GRANTS
        for body in registry:
            data = dict(body)
            assert module.fingerprint_of(data) == data["fingerprint"], (relative, data["grant_id"])
            pinned = dict(module._SPECS[data["grant_id"]]).get("fingerprint")
            assert data["fingerprint"] == pinned, (relative, data["grant_id"])
