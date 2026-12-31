"""P3-387 (FD-TONE-09 to FD-TONE-11): which GI pressure grant a NEW development session can run under, and what the older ones still do.

The audit found that after the promotion of 2026-11-16 the older pressure point (``gi_pressure_committed``, grant version 1) was still a second
accepted configuration of the live gate: an environment that named it opened a new authoritative session. The faculty decided it must stay
replayable and must not be selectable for new sessions. This file defends that, and the re-ligation that the successor core required:

  * three grants are registered; versions 1 and 2 are byte for byte what they were (fingerprints pinned here, typed again);
  * version 3 is version 2's scope on the successor core, with only declared differences -- the same snapshot, cases, domain, environments, window,
    boundary, failure policy and overlay; no new authority; norepinephrine and the Amendment-3 reader named as NOT granted;
  * by ORDINARY configuration a superseded version opens nothing; only an explicit historical reconstruction names it, the declaration is never
    honoured from a Secret, and it is checked against what the live certified core actually rebuilds;
  * a reconstruction says what it is: it is not a new development session.

Tests marked ``ordinary_configuration`` run without the session-wide declaration ``conftest.py`` installs for the older suites.
"""
import copy
import pathlib
import re

import pytest

import runtime_authority as ra
import runtime_pressure_grant as grants
import runtime_pressure_snapshot as ps
import runtime_shadow as rs
import runtime_shadow_evidence as ev
import test_runtime_authority as base

#: La raiz del arbol, para leer el Decision File (`TD-1302`).
ROOT = pathlib.Path(__file__).resolve().parent

V1_POINT, V2_POINT = grants.PRESSURE_SNAPSHOT_ID, grants.PRESSURE_SNAPSHOT_ID_V2
A2 = {"version_id": "PHASE2_AMENDMENT_2", "digest": "a0af7d08fec3aaf93606b5635cad9f26980428a5ab8d8f66afb1317bb4586ce2"}
#: PHASE2_AMENDMENT_4 (FD-A4-03): el predecesor INMEDIATO del nucleo vivo. La cadena de reconstrucciones es de un solo
#: paso: el nucleo vivo ofrece su predecesor inmediato y ninguno anterior, asi que una reconstruccion declarada de la
#: version 1 o la 2 -- ligadas a PHASE2_AMENDMENT_2 -- ya no abre nada por configuracion ordinaria, y hay que pasarle
#: su linaje reconstruido a mano. Es una consecuencia declarada de la cuarta enmienda, no un fallo.
A3 = {"version_id": "PHASE2_AMENDMENT_3", "digest": "867bac09e09bb5c04629e73fbbdec0f7e1f100da17ef8966f580ba91067a7c9c"}
FLAG = "MRS_PHASE3_HISTORICAL_RECONSTRUCTION"
RUN = {"case_id": "gi_bleed_57m", "environment": "development", "family": "gi_bleed", "domain": grants.DOMAIN}


def _plain(value):
    """A frozen grant as plain, editable data."""
    if hasattr(value, "items"):
        return {key: _plain(item) for key, item in value.items()}
    return tuple(_plain(item) for item in value) if isinstance(value, tuple) else value


def _live() -> dict:
    return {"version_id": rs.CORE_LINEAGE[-1].version_id, "digest": rs.CORE_LINEAGE[-1].digest}


def _env(point: str, **more) -> dict:
    env = {key: value for key, value in base.DEV_ENV.items() if key != FLAG}
    env[ra.SNAPSHOT_FLAG] = point
    if point == V2_POINT:
        env[ps.SNAPSHOT_FLAG] = ps.SNAPSHOT_ID
    env.update(more)
    return env


# -- the registry ----------------------------------------------------------------------------------------------------------------------

def test_six_grants_are_registered_and_the_five_older_ones_are_what_they_were():
    """PHASE2_AMENDMENT_4 (FD-A4-03): la concesion gano su cuarta version, otro re-ligado puro de linaje. Las tres
    anteriores siguen registradas, inmutables y validas, y ninguna abre una sesion nueva.

    FD-A4-05 (adaptacion declarada, 2026-12-20): y una QUINTA, el re-ligado de la cuarta sobre el candidato reparado
    -- el agujero de reconstruccion del modulo de etapa se corrigio en su propio archivo y eso movio el digesto del
    candidato; una concesion no se edita nunca. Lo que esta prueba protege no cambia: la lista exacta, la huella
    fijada de cada version anterior, su inmutabilidad y que ninguna superada abre una sesion nueva."""
    # PHASE2_AMENDMENT_5 (FD-A5-12, adaptacion declarada): la lista se RECORRE por los vinculos de sucesion del propio
    # modulo en vez de escribirse version por version -- lo que la vuelve mas fuerte, porque ademas exige una sola
    # raiz, ninguna huerfana, ningun bucle y que el orden del registro sea el de la sucesion. Las DOS huellas
    # historicas que esta prueba fija por literal se quedan como estan: son el pin de inmutabilidad de la version 1 y
    # de la 2, y escribirlas aqui es justo lo que impide que un cuerpo publicado se reescriba en silencio.
    import test_grant_version as gv
    walk = gv.chain(grants)
    assert [item["grant_id"] for item in grants.REGISTERED_GRANTS] == list(walk)
    assert len(walk) >= 6 and walk[0] == grants.GRANT_ID == "GI_PRESSURE_DEVELOPMENT_AUTHORITY_GRANT_V1"
    assert [item["grant_version"] for item in grants.REGISTERED_GRANTS] == list(range(1, len(walk) + 1))
    assert all(name.endswith(f"_V{index}") for index, name in enumerate(walk, start=1))
    assert FLAG == grants.HISTORICAL_RECONSTRUCTION_FLAG
    assert grants.GRANT["fingerprint"] == grants.GRANT_FINGERPRINT == "3c29c2b9eb070ea1728bea2b17fd4484ff42c5105070c9402b17e73b29c3c136"
    assert grants.GRANT_V2["fingerprint"] == grants.GRANT_FINGERPRINT_V2 == "8a91145dbfe899dffdc5de1ed28b116c61f4fa5b462a49979727ce8b05b3642f"
    # y cada version registrada lleva la huella de SU PROPIO cuerpo, calculada aqui y no copiada del modulo
    for item in grants.REGISTERED_GRANTS:
        body = {key: value for key, value in dict(item).items() if key != "fingerprint"}
        assert item["fingerprint"] == grants.fingerprint_of(body), item["grant_id"]
    for grant in grants.REGISTERED_GRANTS:
        assert grants.grant_problems(grant) == [], grant["grant_id"]
        assert grants.lineage_of(grant)["version_id"] in {version.version_id for version in rs.CORE_LINEAGE}
        with pytest.raises(TypeError):
            grant["status"] = "REVOKED"
    assert grants.lineage_of(grants.GRANT) == grants.lineage_of(grants.GRANT_V2) == A2
    assert grants.lineage_of(grants.GRANT_V3)["version_id"] == "PHASE2_AMENDMENT_3"
    # PHASE2_AMENDMENT_5 (FD-A5-12): la que liga el nucleo VIVO es la vigente, resuelta por la cadena.
    assert grants.lineage_of(grants.LIVE_GRANT) == _live()
    # PHASE2_AMENDMENT_5 (FD-A5-12, adaptacion declarada): NINGUNA version superada liga el nucleo vivo, y eso se
    # afirma de TODAS, no de dos. Puede nombrar otro miembro del linaje -- una re-ligacion que cruza de miembro -- o el
    # mismo miembro con otro digesto -- una reparacion del candidato antes de certificarlo --, y en los dos casos el
    # arbol vivo ya no produce su digesto. Es la consecuencia declarada de la inmutabilidad de una concesion emitida, y
    # se afirma en vez de ocultarse. Antes se escribia para las dos versiones que existian; derivarla de `SUPERSEDED`
    # la cubre entera y no vuelve a costar una edicion por re-ligacion.
    assert set(grants.SUPERSEDED) == set(gv.chain(grants)[:-1]), "las superadas son exactamente la cadena menos la viva"
    for name in grants.SUPERSEDED:
        superada = next(item for item in grants.REGISTERED_GRANTS if item["grant_id"] == name)
        assert grants.lineage_of(superada)["digest"] != _live()["digest"], name
        assert grants.lineage_of(superada)["version_id"] in {version.version_id for version in rs.CORE_LINEAGE}, name
    # PHASE2_AMENDMENT_5 (FD-A5-12, adaptacion declarada): los eslabones se afirman RECORRIENDO la cadena, uno a uno,
    # en vez de escribir cada par. Es la misma afirmacion para todos los eslabones que haya y no vuelve a costar una
    # edicion por re-ligacion.
    for earlier, later in zip(walk, walk[1:]):
        assert dict(grants.SUPERSEDED[earlier])["by"] == later, (earlier, later)
    assert set(grants.SUPERSEDED) == set(walk[:-1])
    # *[`TD-1302`, 2026-12-31: aqui habia una LISTA CERRADA de prefijos de decision -- `FD-TONE`, `FD-A4`, `FD-A5`,
    # `FD-A6`, `FD-A7`, `FD-VIEW` -- que cada re-ligacion obliga a editar: la OCTAVA enmienda cito `FD-A8-01` y la
    # prueba se puso roja sin que la cadena, el alcance ni la inmutabilidad de ninguna version cambiaran. Lo que la
    # linea protege es que **cada supersesion cite una decision docente**, no que la decision pertenezca a una de seis
    # familias. Eso se comprueba estructuralmente: el Decision File por su ruta, y una etiqueta BIEN FORMADA. Y se
    # anade lo que la lista cerrada no comprobaba nunca -- si la etiqueta citada EXISTE como fila del Decision File --,
    # que es mas estrecho, no mas flojo.]*
    tags_of = {}
    for name, entry in grants.SUPERSEDED.items():
        reference = entry["decision_reference"]
        assert "docs/COLA_DECISIONES_AI_ADVISOR.md" in reference, (name, reference)
        tags = tuple(re.findall(r"FD-[A-Z0-9]+-\d+", reference))
        assert tags, (name, "una supersesion sin etiqueta de decision bien formada", reference)
        tags_of[name] = tags
    # Y de las etiquetas citadas, CUALES estan de verdad en el Decision File.
    #
    # *[`TD-1302` · `TD-2253`, 2026-12-31]* Aqui se declaraba que faltaba UNA, `FD-A8-01`, citada por las tres piezas
    # de la octava re-ligacion. **Ya no falta**: el mandato del 2026-12-31 autorizo resolverla «mediante documentacion
    # de la decision real, sin fabricar aprobaciones historicas», y la seccion «FD-A8 y FD-P9» del Decision File asienta
    # la decision que de verdad existe -- el mandato docente del 2026-12-31, citado textualmente en el campo
    # `authorized` del registro sellado de la enmienda -- diciendo que NO certifica, NO valida clinicamente, NO aprueba
    # ninguna magnitud y NO amplia ninguna autoridad. El conjunto se vacia, y vacio es como se queda: a partir de aqui
    # una etiqueta citada SIN fila pone esta prueba roja, que es mas estrecho que declararla.
    decision_file = (ROOT / "docs" / "COLA_DECISIONES_AI_ADVISOR.md").read_text(encoding="utf-8")
    sin_fila = sorted({tag for tags in tags_of.values() for tag in tags if tag not in decision_file})
    assert sin_fila == [], sin_fila
    # Control positivo del recorrido, para que `== []` no pase por vacio: una etiqueta que nadie escribio nunca.
    assert "FD-NUNCA-99" not in decision_file
    # Y la otra mitad de `TD-1302`, que la lista cerrada tampoco cubria: las etiquetas que citan los cuerpos de
    # concesion del repositorio ENTERO, no solo las superadas de este modulo. Eran tres sin fila -- `FD-A8-01`,
    # `FD-P9-01` y `FD-P9-10` -- y son cero. `FD-P9-02` a `FD-P9-09` **no se fabricaron**: el cuerpo de la concesion
    # del relleno capilar cita un rango de diez y la decision real se asento como documento de etapa, cosa que la
    # propia seccion declara. Por eso se exige que las CITADAS esten, no que el rango cuadre.
    citadas = {}
    for modulo in ("runtime_pressure_grant.py", "runtime_ne_grant.py", "perfusion_view/grant.py"):
        for linea in (ROOT / modulo).read_text(encoding="utf-8").splitlines():
            if "COLA_DECISIONES_AI_ADVISOR.md" in linea:
                for tag in re.findall(r"FD-[A-Z0-9]+-\d+", linea):
                    citadas.setdefault(tag, set()).add(modulo)
    assert {"FD-A8-01", "FD-P9-01", "FD-P9-10"} <= set(citadas), sorted(citadas)
    assert sorted(tag for tag in citadas if tag not in decision_file) == [], sorted(
        (tag, sorted(citadas[tag])) for tag in citadas if tag not in decision_file)
    assert grants.LIVE_GRANT_ID == walk[-1] and grants.LIVE_GRANT["grant_id"] == walk[-1]
    assert grants.LIVE_GRANT_FINGERPRINT == grants.LIVE_GRANT["fingerprint"]
    assert [item["grant_id"] for item in grants.REGISTERED_GRANTS if not grants.is_superseded(item["grant_id"])] == [walk[-1]]
    # Las superadas que nombran el MISMO punto de presion que la viva son los re-ligados puros: las que ninguna otra
    # condicion de configuracion sabe distinguir de una sesion viva, y por eso el entorno de revision las rechaza por
    # nombre. Lo que se afirma aqui, y no es una tautologia: que la PRIMERA version NO esta entre ellas -- nombra el
    # punto anterior a la promocion -- y que todas las de la promocion en adelante si.
    point_of = {item["grant_id"]: dict(item["pressure_snapshot"])["id"] for item in grants.REGISTERED_GRANTS}
    on_the_live_point = [name for name in walk if point_of[name] == point_of[walk[-1]]]
    assert walk[0] not in on_the_live_point, "la version 1 nombra el punto anterior a la promocion"
    assert len(on_the_live_point) >= 5 and on_the_live_point == list(walk[len(walk) - len(on_the_live_point):])
    assert grants.SUPERSEDED_ON_THE_LIVE_POINT == set(on_the_live_point) - {walk[-1]}


def test_version_three_is_version_twos_scope_on_the_successor_core_and_nothing_more():
    v2, v3 = dict(grants.GRANT_V2), dict(grants.LIVE_GRANT)
    declared = {"grant_id", "grant_version", "core_lineage", "promotion", "lineage_rebind", "decision_reference", "issued_on", "not_granted", "fingerprint"}
    assert {key for key in set(v2) | set(v3) if v2.get(key) != v3.get(key)} == declared
    for key in ("kind", "authority_mode", "status", "purpose", "domain", "excluded_domains", "family", "cases", "environments", "window", "pressure_snapshot",
                "collapse_boundary", "failure_policy", "consciousness_overlay"):
        assert v2[key] == v3[key], key
    assert "promotion" not in v3 and "lineage_rebind" not in v2
    rebind = dict(v3["lineage_rebind"])
    # FD-A4-05 (adaptacion declarada): la viva es ahora la quinta, que re-liga la cuarta sobre el candidato reparado.
    # Lo que la prueba protege es lo mismo: que un re-ligado sea SOLO un re-ligado, y que el alcance de la version 2
    # llegue intacto hasta la viva, sea cual sea la distancia en versiones.
    # PHASE2_AMENDMENT_5 (FD-A5-12, adaptacion declarada): a QUIEN supera la viva sale de la cadena de sucesion, no de
    # un literal, asi que una re-ligacion nueva no vuelve a romper esta linea. Lo que protege es lo mismo.
    import test_grant_version as gv
    walk = gv.chain(grants)
    previous = next(item for item in grants.REGISTERED_GRANTS if item["grant_id"] == walk[-2])
    assert rebind["kind"] == "LINEAGE_REBIND_ONLY" and rebind["supersedes_grant_id"] == walk[-2]
    assert dict(rebind["from_core"]) == grants.lineage_of(previous)
    assert dict(rebind["to_core"]) == _live() == dict(v3["core_lineage"])
    assert (rebind["pressure_snapshot_unchanged"], rebind["scope_unchanged"], rebind["new_calibration"], rebind["new_authority"]) == (True, True, False, False)
    assert rebind["successor_reader_declared_by_this_authority"] is False
    # Un re-ligado que NO cruza de miembro es una reparacion del mismo candidato y no puede traer fisiologia: tiene que
    # decirlo con "none:". Uno que SI cruza de miembro nombra lo que ese sucesor anade, y por eso se exige que lo
    # declare -- lo que no puede es callarlo ni decir que no anade nada cuando el miembro cambio.
    crossed = dict(rebind["from_core"])["version_id"] != dict(rebind["to_core"])["version_id"]
    assert isinstance(rebind["successor_physiology"], str) and len(rebind["successor_physiology"]) > 20
    if not crossed:
        assert rebind["successor_physiology"].startswith("none:"), "un re-ligado por reparacion no trae fisiologia nueva"
    else:
        assert not rebind["successor_physiology"].startswith("none:"), \
            "un re-ligado que cambia de miembro del linaje no puede declarar que no hay fisiologia nueva"
    assert A3 == grants.lineage_of(grants.GRANT_V3), "la tercera sigue nombrando PHASE2_AMENDMENT_3"
    assert "GI_BLOOD_RESUSCITATION_LOW_END_RESPONSE" in rebind["monitored_limitation"]
    kept = set(v2["not_granted"]) - {"Amendment 3 physiology"}
    assert kept <= set(v3["not_granted"])
    assert {"norepinephrine", "any vasopressor or other vascular-tone intervention", "the Amendment 3 vasoconstrictor reader", "source control",
            "consciousness authority", "terminal semantics", "resident deployment", "clinical validation"} <= set(v3["not_granted"])
    # PHASE2_AMENDMENT_5 (FD-A5-12): a quien supera sale de la cadena de sucesion.
    assert grants.summary(grants.LIVE_GRANT)["lineage_decision"] == "LINEAGE_REBIND_ONLY" \
        and grants.summary(grants.LIVE_GRANT)["supersedes_grant_id"] == gv.chain(grants)[-2]


def test_a_rebind_that_claims_more_than_a_rebind_is_refused_by_name():
    body = _plain(grants.LIVE_GRANT)
    for change in ({"new_authority": True}, {"new_calibration": True}, {"scope_unchanged": False}, {"pressure_snapshot_unchanged": False},
                   {"successor_reader_declared_by_this_authority": True}, {"supersedes_grant_id": grants.GRANT_ID}, {"kind": "NEW_GRANT"},
                   {"to_core": A2}, {"from_core": _live()}, {"the_live_core_rebuilds_the_earlier_lineage_exactly": False}):
        forged = {**body, "lineage_rebind": {**body["lineage_rebind"], **change}}
        forged["fingerprint"] = grants.fingerprint_of(forged)
        found = grants.grant_problems(forged)
        assert grants.REBIND_POLICY_WRONG in found and grants.FINGERPRINT_NOT_PINNED in found, change
    with_promotion = {**body, "promotion": dict(grants.GRANT_V2["promotion"])}
    assert grants.REBIND_POLICY_WRONG in grants.grant_problems(with_promotion)
    on_the_old_core = {**body, "core_lineage": A2}
    assert grants.CORE_MISMATCH in grants.grant_problems(on_the_old_core)
    v2_with_a_rebind = {**dict(grants.GRANT_V2), "lineage_rebind": body["lineage_rebind"]}
    assert grants.REBIND_POLICY_WRONG in grants.grant_problems(v2_with_a_rebind)


# -- which grant a run stands under ------------------------------------------------------------------------------------------------------

def test_an_unqualified_run_gets_the_one_live_version_and_a_declaration_gets_only_the_grant_it_names():
    import test_grant_version as gv
    walk = gv.chain(grants)
    assert grants.grant_for_snapshot(V2_POINT) is grants.LIVE_GRANT
    assert grants.grant_for_snapshot(V1_POINT) is None                                        # only a superseded version binds the older point
    assert grants.grant_for_snapshot(V2_POINT, grants.GRANT_ID_V2) is grants.GRANT_V2
    assert grants.grant_for_snapshot(V1_POINT, grants.GRANT_ID) is grants.GRANT
    assert grants.grant_for_snapshot(V2_POINT, grants.GRANT_ID) is grants.LIVE_GRANT            # a declaration that names ANOTHER snapshot's grant changes nothing
    assert grants.grant_for_snapshot(V1_POINT, grants.GRANT_ID_V2) is None
    assert grants.grant_for_snapshot(V2_POINT, grants.LIVE_GRANT_ID) is grants.LIVE_GRANT         # the live version is not a "reconstruction"
    for junk in ("", "V1", "gi_pressure_committed", grants.GRANT_ID.lower(), 1, object()):
        assert grants.grant_for_snapshot(V1_POINT, junk) is None and grants.grant_for_snapshot(V2_POINT, junk) is grants.LIVE_GRANT
    assert grants.grant_for_snapshot("another_point") is None and grants.grant_for_snapshot(None, grants.GRANT_ID) is None
    assert grants.reconstruction_named({FLAG: grants.GRANT_ID}) == grants.GRANT_ID and grants.reconstruction_named({FLAG: f"  {grants.GRANT_ID_V2} "}) == grants.GRANT_ID_V2
    # 2026-12-28: aquí había escrito además el id de la versión viva por LITERAL con su número, que era la misma
    # afirmación dos veces y envejeció mal: al re-ligar sobre la Enmienda 6 esa versión pasó a estar SUPERADA y nombrarla
    # es ahora una reconstrucción legítima, así que el literal afirmaba lo contrario de lo cierto. En su lugar va el
    # invariante SIN número de versión, que es más fuerte: la viva nunca es una reconstrucción y TODAS las superadas sí.
    for value in ("", "1", "true", grants.LIVE_GRANT_ID, grants.GRANT_ID.lower()):
        assert grants.reconstruction_named({FLAG: value}) is None, value
    for superada in walk[:-1]:
        assert grants.reconstruction_named({FLAG: superada}) == superada, superada
    assert grants.reconstruction_named({}) is None and grants.reconstruction_named(None) is None


def test_a_superseded_grant_authorizes_nothing_by_ordinary_configuration():
    ok, reasons = grants.permits(**RUN, snapshot_id=V1_POINT, lineage=_live())
    assert not ok and any(reason.startswith(f"{grants.SUPERSEDED_FOR_NEW_SESSIONS}: {grants.GRANT_ID} ") for reason in reasons)
    ok, reasons = grants.permits(**RUN, snapshot_id=V1_POINT, lineage=A2)                      # even on the lineage it names
    assert not ok and any(reason.startswith(f"{grants.SUPERSEDED_FOR_NEW_SESSIONS}: {grants.GRANT_ID} ") for reason in reasons)
    ok, reasons = grants.permits(**RUN, snapshot_id=V2_POINT, lineage=A2)                      # version 2's own lineage, no declaration: superseded, and version 3 names another core
    assert not ok and grants.CORE_MISMATCH in reasons and any(grants.GRANT_ID_V2 in reason and reason.startswith(grants.SUPERSEDED_FOR_NEW_SESSIONS) for reason in reasons)
    assert grants.permits(**RUN, snapshot_id=V2_POINT, lineage=_live()) == (True, [])        # the one live version
    for case in ("gi_bleed_57m", "gi_bleed_72f"):
        assert grants.permits(**{**RUN, "case_id": case}, snapshot_id=V2_POINT, lineage=_live())[0] is True
    assert grants.permits(**{**RUN, "case_id": "acs_70f_left_main"}, snapshot_id=V2_POINT, lineage=_live())[0] is False
    assert grants.permits(**{**RUN, "environment": "production"}, snapshot_id=V2_POINT, lineage=_live())[0] is False
    assert grants.permits(**{**RUN, "domain": ("sbp", "dbp", "map", "mental_status")}, snapshot_id=V2_POINT, lineage=_live()) == (False, [grants.DOMAIN_NOT_PRESSURE])


def test_a_declared_reconstruction_needs_the_live_core_to_rebuild_the_grants_lineage():
    declared = {"historical_reconstruction": grants.GRANT_ID}
    assert grants.permits(**RUN, snapshot_id=V1_POINT, lineage=_live(), **declared, rebuilt_lineages=(A2,)) == (True, [])
    ok, reasons = grants.permits(**RUN, snapshot_id=V1_POINT, lineage=_live(), **declared)
    assert not ok and any(reason.startswith(grants.RECONSTRUCTION_NOT_POSSIBLE) for reason in reasons)
    for wrong in (({"version_id": "PHASE2_AMENDMENT_2", "digest": "f" * 64},), (_live(),), ({"version_id": "PHASE2_AMENDMENT_1", "digest": A2["digest"]},), ("PHASE2_AMENDMENT_2",), (None,)):
        ok, reasons = grants.permits(**RUN, snapshot_id=V1_POINT, lineage=_live(), **declared, rebuilt_lineages=wrong)
        assert not ok and any(reason.startswith(grants.RECONSTRUCTION_NOT_POSSIBLE) for reason in reasons), wrong
    # the declaration opens the grant it names and no other: version 1 declared does not open version 2's snapshot under version 2
    assert grants.permits(**RUN, snapshot_id=V2_POINT, lineage=A2, **declared, rebuilt_lineages=(A2,))[0] is False
    assert grants.permits(**RUN, snapshot_id=V2_POINT, lineage=_live(), historical_reconstruction=grants.GRANT_ID_V2, rebuilt_lineages=(A2,)) == (True, [])
    # a reconstruction runs on the LIVE core: a caller that names another one as "live" is refused, whatever it says the core rebuilds (review finding 8)
    for forged in (A2, {"version_id": "x", "digest": "y"}, {}):
        ok, reasons = grants.permits(**RUN, snapshot_id=V1_POINT, lineage=forged, **declared, rebuilt_lineages=(A2,))
        assert not ok and len(reasons) == 1 and reasons[0].startswith(grants.CORE_MISMATCH), forged
    # and a declared reconstruction that cannot be honoured is decided by that grant alone: it never falls through to the live version
    ok, reasons = grants.permits(**RUN, snapshot_id=V2_POINT, lineage=_live(), historical_reconstruction=grants.GRANT_ID_V2)
    assert not ok and len(reasons) == 1 and reasons[0].startswith(grants.RECONSTRUCTION_NOT_POSSIBLE)
    # and a reconstruction widens nothing else
    assert grants.permits(**{**RUN, "case_id": "acs_70f_left_main"}, snapshot_id=V1_POINT, lineage=_live(), **declared, rebuilt_lineages=(A2,))[0] is False
    assert grants.permits(**{**RUN, "environment": "production"}, snapshot_id=V1_POINT, lineage=_live(), **declared, rebuilt_lineages=(A2,))[0] is False


def test_the_live_core_offers_every_ancestor_it_rebuilds_and_only_while_the_lineage_holds(monkeypatch):
    """PHASE2_AMENDMENT_4 (FD-A4-03): cada ancestro que la etapa viva sabe reconstruir, del mas cercano al mas lejano.
    Una cadena de un solo paso dejaba sin poder abrirse las concesiones ligadas a miembros mas antiguos."""
    # PHASE2_AMENDMENT_5 (FD-A5-12, adaptacion declarada): lo esperado se DERIVA del linaje -- TODOS los miembros por
    # debajo del activo, del mas cercano al mas lejano, cada uno con su digesto certificado -- en vez de nombrar tres.
    # Es una afirmacion mas fuerte que la terna literal: si la etapa viva dejara de poder reconstruir uno cualquiera,
    # aqui falla. Y los controles negativos siguen intactos, ahora sobre la etapa que el linaje nombre.
    import importlib
    from test_core_stage import NEWEST as live_stage
    names = [version.version_id for version in rs.CORE_LINEAGE]
    active = rs.CORE_LINEAGE[-1].version_id
    ancestors = [{"version_id": version.version_id, "digest": version.digest}
                 for version in reversed(rs.CORE_LINEAGE[:names.index(active)])]
    # PHASE2_AMENDMENT_8 (`TD-2407`, adaptacion declarada): lo esperado se deriva de las DOS formas declaradas en que
    # una etapa dice que reconstruye un ancestro, no de una sola. La afirmacion de antes --"el unico ancestro que la
    # etapa viva no sabe recomputar hoy es el primero"-- describia el arbol de antes de `TD-1901`: la octava enmienda
    # comprueba a la primera por la via de VERIFICACION (`amendment_1_verifies`), porque nunca definio
    # `amendment_1_digest_now`, y ese hueco se cerro dentro de esta misma linea. Lo que la prueba protege no se afloja:
    # sigue exigiendo que lo ofrecido sea un subconjunto ORDENADO de los ancestros, con el digesto certificado de cada
    # uno, que la etapa viva pueda NOMBRAR cada uno --la cadena es tan honda como alcancen sus funciones, nunca mas-- y
    # que el hueco, si lo hubiera, quede declarado. Lo que cambia es que ahora cuentan las dos vias, y se anade la
    # afirmacion nueva: hoy NO hay hueco, y la primera se cierra por la via de verificacion y no por la primaria.
    def _declared_route(version_id):
        """Como la etapa VIVA declara que reconstruye este ancestro, o ``None`` si no lo declara de ninguna forma."""
        primaria = ev._recomputation_name(version_id)
        if primaria and hasattr(live_stage, primaria):
            return ("RECOMPUTATION", primaria)
        verificacion = ev._verification_name(version_id)
        if verificacion and hasattr(live_stage, verificacion):
            return ("VERIFICATION", verificacion)
        return None

    offered = list(ev.rebuilt_predecessors())
    assert offered == [item for item in ancestors if _declared_route(item["version_id"])]
    assert all(item in ancestors for item in offered) and offered[-1] == {"version_id": "PHASE2_CLOSURE", "digest": rs.PHASE2_DIGEST}
    assert len(offered) >= 3 and A3 in offered and A2 in offered, \
        "los dos ancestros que las concesiones superadas nombran siguen ofreciendose"
    assert [item["version_id"] for item in ancestors if item not in offered] == [], \
        "hoy la etapa viva reconstruye TODOS sus ancestros; si alguno dejara de estarlo, aqui se declara"
    assert _declared_route("PHASE2_AMENDMENT_1") == ("VERIFICATION", "amendment_1_verifies"), \
        "la primera enmienda se cierra por la segunda forma declarada, no por la primaria (`TD-1901`)"
    assert not hasattr(live_stage, "amendment_1_digest_now"), \
        "si la etapa viva ganara la via primaria para la primera, esta prueba lo tiene que decir en vez de callarlo"
    monkeypatch.setattr(ev, "core_lineage_verdict", lambda: {"ok": False, "active_core": rs.CORE_LINEAGE[-1].version_id})
    assert ev.rebuilt_predecessors() == ()
    monkeypatch.undo()
    # la etapa VIVA es quien recalcula a cada ancestro: se rompe el recomputo del mas cercano y deja de ofrecerse
    nearest = offered[0]["version_id"]
    via, accessor = _declared_route(nearest)
    # Se rompe por la via que la etapa declara para ESE ancestro, y la respuesta rota es la que esa via no acepta:
    # un digesto que no es el certificado, o un veredicto que no prueba la reversion.
    roto = (lambda: "f" * 64) if via == "RECOMPUTATION" else (lambda: {"digest_recomputes": False, "reversal_proven": False})
    monkeypatch.setattr(live_stage, accessor, roto)
    assert [item["version_id"] for item in ev.rebuilt_predecessors()] == [item["version_id"] for item in offered[1:]]
    monkeypatch.undo()
    # y el control que `TD-1901` hace falta: se rompe la via de VERIFICACION del ancestro que solo tiene esa, y ese
    # ancestro --y solo ese-- deja de ofrecerse. Sin este control la segunda via podria no estar midiendo nada.
    monkeypatch.setattr(live_stage, "amendment_1_verifies", lambda: {"digest_recomputes": True, "reversal_proven": False})
    assert [item["version_id"] for item in ev.rebuilt_predecessors()] == \
        [item["version_id"] for item in offered if item["version_id"] != "PHASE2_AMENDMENT_1"]
    monkeypatch.undo()

    def broken():
        raise OSError("no record")
    monkeypatch.setattr(ev, "core_lineage_verdict", broken)
    assert ev.rebuilt_predecessors() == ()


# -- the gate and the site, by ordinary configuration ---------------------------------------------------------------------------------

@pytest.mark.ordinary_configuration
def test_the_older_point_opens_no_new_session_by_ordinary_configuration(gi_state):
    import os
    assert FLAG not in os.environ
    env = _env(V1_POINT)
    decision = ra.gate(gi_state, environ=env, unsupported=())
    assert not decision.granted and any(grants.SUPERSEDED_FOR_NEW_SESSIONS in reason for reason in decision.reasons), decision.reasons
    assert ra.open_site(gi_state, environ=env) is None
    assert ra.historical_reconstruction(env) is None and ra.historical_reconstruction() is None


@pytest.mark.ordinary_configuration
def test_the_ratified_snapshot_opens_under_the_live_version_by_ordinary_configuration(gi_state):
    env = _env(V2_POINT)
    decision = ra.gate(gi_state, environ=env, unsupported=())
    assert decision.granted, decision.to_dict()
    site = ra.open_site(gi_state, environ=env)
    assert site is not None and "historical_reconstruction" not in site.eligibility
    assert site.grant is grants.LIVE_GRANT and site.grant["fingerprint"] == grants.LIVE_GRANT_FINGERPRINT
    assert grants.summary(site.grant)["pressure_snapshot_id"] == V2_POINT and grants.summary(site.grant)["core_version"] == rs.CORE_LINEAGE[-1].version_id


def test_a_declared_reconstruction_opens_the_older_point_and_says_it_is_not_a_new_session(gi_state):
    """PHASE2_AMENDMENT_4 (FD-A4-03): la reconstruccion de la version 1, ligada a PHASE2_AMENDMENT_2, vuelve a abrir
    con el cuarto sucesor vivo, porque la cadena ofrece ese ancestro y el nucleo vivo lo reconstruye byte a byte."""
    env = _env(V1_POINT, **{FLAG: grants.GRANT_ID})
    assert ra.historical_reconstruction(env) == grants.GRANT_ID
    decision = ra.gate(gi_state, environ=env, unsupported=())
    assert decision.granted, decision.to_dict()
    site = ra.open_site(gi_state, environ=env)
    assert site is not None and site.grant is grants.GRANT
    said = site.eligibility["historical_reconstruction"]
    assert said["grant_id"] == grants.GRANT_ID and said["superseded_by"] == grants.GRANT_ID_V2 and said["is_a_new_development_session"] is False
    assert said["live_core"] == _live() and said["rebuilt_core"] == A2 and said["declared_by"] == FLAG


@pytest.mark.ordinary_configuration
def test_a_declaration_is_never_honoured_from_a_secret_and_a_wrong_one_declares_nothing(gi_state, monkeypatch):
    env = _env(V1_POINT, **{FLAG: grants.GRANT_ID})
    monkeypatch.setattr(rs, "_named_in_secrets", lambda name: name == FLAG)
    assert ra.historical_reconstruction(env) is None
    assert not ra.gate(gi_state, environ=env, unsupported=()).granted and ra.open_site(gi_state, environ=env) is None
    monkeypatch.undo()
    # Ver la nota de arriba: el literal con número se quita y queda la indirección, que dice lo mismo sin envejecer.
    for value in (grants.GRANT_ID_V2, grants.LIVE_GRANT_ID, "1"):
        wrong = _env(V1_POINT, **{FLAG: value})
        assert not ra.gate(gi_state, environ=wrong, unsupported=()).granted, value
        assert ra.open_site(gi_state, environ=wrong) is None, value


@pytest.mark.ordinary_configuration
def test_a_reconstruction_is_refused_when_the_live_core_does_not_rebuild_the_grants_lineage(gi_state, monkeypatch):
    env = _env(V1_POINT, **{FLAG: grants.GRANT_ID})
    monkeypatch.setattr(ev, "rebuilt_predecessors", lambda: ())
    decision = ra.gate(gi_state, environ=env, unsupported=())
    assert not decision.granted and any(grants.RECONSTRUCTION_NOT_POSSIBLE in reason for reason in decision.reasons), decision.reasons
    assert ra.open_site(gi_state, environ=env) is None


@pytest.fixture(scope="module")
def gi_state():
    import pilot_acceptance
    return copy.deepcopy(pilot_acceptance.Encounter(base.CASE).state)
