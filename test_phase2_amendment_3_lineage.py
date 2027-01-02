"""PHASE2_AMENDMENT_3: el linaje certificado del nucleo y la compuerta de digesto del runtime, sobre el nucleo VIVO.

(Las pruebas de la compuerta sobre el nucleo vivo vivian en test_phase2_amendment_2_lineage.py; al llegar un tercer
sucesor pasaron aqui, como pasaron de la primera enmienda a la segunda. Aquel archivo conserva lo que es del segundo
sucesor, leido sobre SU arbol. PHASE2_AMENDMENT_4: con un cuarto sucesor las pruebas del nucleo VIVO viven ahora en
test_phase2_amendment_4_lineage.py, y este archivo conserva lo que es del tercero, leido sobre SU arbol por la
fixture de modulo.)

La compuerta dejo de comparar el arbol vivo con UNA constante. Ahora exige cuatro cosas a la vez:

  1. el cierre historico sigue verificando (desde los archivos vivos, por la reversion declarada);
  2. el digesto vivo es miembro del linaje;
  3. ese miembro esta CERTIFICADO (el cierre por construccion; un sucesor solo por su registro ligado);
  4. los archivos recalculan al digesto de ese miembro, tambien por la definicion del propio sucesor.

Cada una tiene aqui su control negativo. TODAS las pruebas leen el linaje real: ninguna usa la vista previa de
certificacion del arnes (marcador ``real_core_lineage``).
"""
import dataclasses
import json
import re
from pathlib import Path

import pytest
import reader_succession as succession

import runtime_shadow as rs
import runtime_shadow_evidence as ev
from test_core_stage import NEWEST as newest
from clinical_core import amendment_1 as a1
from clinical_core import amendment_2 as a2
from clinical_core import amendment_3 as a3
from clinical_core import amendment_4 as a4

pytestmark = pytest.mark.real_core_lineage
ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_3.json"
CLOSURE, FIRST, SECOND, AMENDMENT = rs.CORE_LINEAGE[0], rs.CORE_LINEAGE[1], rs.CORE_LINEAGE[2], rs.CORE_LINEAGE[3]


@pytest.fixture(autouse=True)
def _third_amendment_tree(request):
    """PHASE2_AMENDMENT_4: this file tests what the THIRD amendment left, so it reads the tree as that amendment left it
    (the fourth stage's insertions reversed and its anchor and files hidden). The live tree has its own tests."""
    # *[2026-12-29, `TD-690`, FD-A7-17]* No se instala para las pruebas marcadas `live_core_tree`, cuyo asunto es el
    # núcleo VIVO —la compuerta del linaje y el veredicto del cierre— y no el árbol de esta enmienda. Por qué, medido:
    # una vista histórica compone sobre la etapa activa y DISTORSIONA lo que la cadena responde (bajo ella el accesor de
    # la etapa activa recomputa el digesto de su PREDECESORA, y la guarda del cierre informa `touched: [15 archivos]`),
    # así que una pregunta sobre el árbol vivo hecha bajo la vista no habla de lo que dice hablar. Lo que lee el árbol de
    # ESTA enmienda no cambia en nada: sigue bajo la vista, prueba por prueba.
    if request.node.get_closest_marker("live_core_tree"):
        yield
        return
    with pytest.MonkeyPatch.context() as patch:
        # MEDIDO el 2026-12-21 y declarado: pedirle el árbol a la etapa MÁS NUEVA (`newest.amendment_3_tree`) parecía
        # lo correcto —una etapa sólo deshace lo suyo— y empeora este archivo de 2 fallas a 19, porque la vista
        # compuesta oculta también las fuentes de la cuarta, que este archivo sí espera ver. Se mantiene la vista de
        # la cuarta y las dos pruebas que leen el texto vivo se adaptan por su cuenta.
        newest.amendment_3_tree(patch)
        yield


@pytest.fixture(autouse=True)
def _fresh_cache():
    ev.core_lineage_cache_clear()
    yield
    ev.core_lineage_cache_clear()


def _record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def _evidence(**changes) -> dict:
    """Un bloque de certificacion COMPLETO para la entrada de la enmienda: lo minimo que hace valer un CERTIFIED."""
    block = {"status": rs.CERTIFIED, "certified_core_digest": AMENDMENT.digest, "candidate_head": "a" * 40,
             "full_suite": {"tests": 11000, "failures": 0, "errors": 0, "skipped": 93},
             "regressions": {"passed": 12, "failed": 0}}
    block.update(changes)
    return block


def _record_at(tmp_path, name, **top) -> "rs.CoreVersion":
    """La entrada de la enmienda apuntando a una copia del registro con los campos de ``top`` reemplazados."""
    record = _record()
    record.update(top)
    path = tmp_path / name
    path.write_text(json.dumps(record), encoding="utf-8")
    return dataclasses.replace(AMENDMENT, record=str(path))


def _certified(monkeypatch):
    """El estado que tendra tras la promocion, para aislar las OTRAS tres condiciones."""
    monkeypatch.setattr(ev, "successor_status", lambda entry: rs.CERTIFIED)


# El registro de linaje ---------------------------------------------------------------------------------

def test_the_lineage_is_immutable_and_roots_at_the_historical_closure():
    # PHASE2_AMENDMENT_5: se comprueba el PREFIJO y no el numero de miembros (ver el archivo de la primera).
    assert isinstance(rs.CORE_LINEAGE, tuple) and len(rs.CORE_LINEAGE) >= 4
    assert rs.CORE_LINEAGE[:4] == (CLOSURE, FIRST, SECOND, AMENDMENT)
    assert dataclasses.is_dataclass(CLOSURE) and CLOSURE.__dataclass_params__.frozen
    with pytest.raises(dataclasses.FrozenInstanceError):
        AMENDMENT.digest = "0" * 64
    assert (CLOSURE.version_id, CLOSURE.parent) == ("PHASE2_CLOSURE", None)
    assert CLOSURE.head == rs.PHASE2_CLOSURE_HEAD == "d2cca46626ed5d45a792ec9456d46fb75fe87731"
    assert CLOSURE.digest == rs.PHASE2_DIGEST == "22b90a6f7f38929cc5c18aa2000579155b4d9109198e35e29ad3991e81d6ce6a"
    assert (FIRST.version_id, FIRST.parent, FIRST.reversal) == ("PHASE2_AMENDMENT_1", "PHASE2_CLOSURE",
                                                                "clinical_core.amendment_1")
    assert FIRST.digest == "10b45ce2967ea55afccb35291afb5bb1f7f1b01eb4a253e6a0736c02a5878635"
    assert (SECOND.version_id, SECOND.parent, SECOND.reversal) == ("PHASE2_AMENDMENT_2", "PHASE2_AMENDMENT_1",
                                                                   "clinical_core.amendment_2")
    assert SECOND.digest == "a0af7d08fec3aaf93606b5635cad9f26980428a5ab8d8f66afb1317bb4586ce2"
    assert (AMENDMENT.version_id, AMENDMENT.parent) == ("PHASE2_AMENDMENT_3", "PHASE2_AMENDMENT_2")
    assert AMENDMENT.reversal == "clinical_core.amendment_3"
    assert not any("status" in field.name for field in dataclasses.fields(rs.CoreVersion))


def test_the_amended_digest_is_new_and_is_what_the_files_recompute_to():
    assert AMENDMENT.digest not in (CLOSURE.digest, FIRST.digest, SECOND.digest)
    assert AMENDMENT.digest == a3.amended_core_digest_now()   # el digesto del TERCER sucesor, por SU definicion
    record = _record()
    assert record["amended"]["core_digest"] == AMENDMENT.digest
    assert record["amended"]["changed_sources"] == sorted(a3.REVERSAL) == [
        "clinical_core/decision_pack.py", "clinical_core/derived.py", "clinical_core/integration.py",
        "clinical_core/provenance.py", "clinical_core/state.py"]
    assert record["amended"]["declared_insertions"] == {k: len(v) for k, v in a3.REVERSAL.items()}
    # PHASE2_AMENDMENT_4: dentro de la vista del cuarto sucesor, ``a3.OWN`` esta ensanchado con los archivos de ESE
    # sucesor (asi es como esa vista oculta sus archivos de los listados). Lo que esta prueba afirma es lo que el
    # TERCER sucesor anadio, que es lo que dice su registro.
    assert record["amended"]["added_sources"] == ["clinical_core/amendment_3.py", "clinical_core/vascular_support.py"]
    assert set(record["amended"]["added_sources"]) <= set(a3.OWN)
    assert record["amended"]["removed_sources"] == []
    assert record["amended"]["clinical_core_modules"] == len(a3.live_core_sources()) == 146
    assert (record["amendment"], record["parent"]) == (AMENDMENT.version_id, AMENDMENT.parent)


def test_the_three_earlier_cores_still_recompute_from_the_live_tree():
    assert a3.amendment_2_digest_now() == SECOND.digest == a3.AMENDMENT_2_DIGEST
    assert a3.amendment_2_verifies() == {"digest_recomputes": True, "reversal_proven": True}
    assert a3.AMENDMENT_1_DIGEST == FIRST.digest
    assert a3.amendment_1_verifies() == {"digest_recomputes": True, "reversal_proven": True}
    assert all(a3.proofs().values()) and sorted(a3.proofs()) == sorted(a3.REVERSAL)
    standing = a3.historical_closure_verifies()
    assert standing == {"reversal_proven": True, "common_untouched": True, "touched": [],
                        "closure_digest_recomputes": True, "closure_record_states_it": True}
    assert a3.historical_closure_digest_now() == rs.PHASE2_DIGEST == ev.historical_closure_digest_now()
    assert a3.non_regression()["pass"] is True
    # and no view is left installed by any of it: the second amendment still reads the live tree as itself
    assert a2._live.__name__ == "_live" and a2.OWN == ("clinical_core/amendment_2.py", "clinical_core/systemic_consciousness.py")
    assert sorted(a2.REVERSAL) == ["clinical_core/decision_pack.py", "clinical_core/derived.py",
                                   "clinical_core/integration.py", "clinical_core/state.py"]




# El cierre historico, intacto ---------------------------------------------------------------------------








# La compuerta real, tal como esta el registro -----------------------------------------------------------




def test_an_unlisted_core_is_named_as_such_and_naming_it_authorizes_nothing(monkeypatch):
    monkeypatch.setattr(ev, "phase2_digest_now", lambda: "ab" * 32)
    assert rs.active_core() == {"core_version": "NOT_IN_THE_LINEAGE", "core_digest": "ab" * 32}
    assert ev.core_lineage_ok() is False



def test_the_three_runtime_sites_ask_the_lineage_and_never_compare_one_constant():
    for name in ("runtime_shadow_evidence.py", "runtime_authority.py"):
        source = (ROOT / name).read_text(encoding="utf-8")
        assert not re.search(r"phase2_digest_now\(\)\s*[!=]=\s*rs\.PHASE2_DIGEST", source), name
    assert (ROOT / "runtime_shadow_evidence.py").read_text(encoding="utf-8").count("core_lineage_ok()") >= 3
    assert '"phase2_digest": ev.core_lineage_ok()' in (ROOT / "runtime_authority.py").read_text(encoding="utf-8")


def test_the_certification_preview_is_an_explicit_test_plugin_and_nothing_loads_it():
    flag, plugin = "MRS_CORE_CERTIFICATION_PREVIEW", "test_core_certification_preview"
    assert flag in (ROOT / f"{plugin}.py").read_text(encoding="utf-8")
    for path in sorted(ROOT.glob("*.py")) + sorted((ROOT / "clinical_core").rglob("*.py")):
        if path.name.startswith("test_"):
            continue                                    # codigo de pruebas: el plugin y quienes lo prueban
        text = path.read_text(encoding="utf-8")
        assert flag not in text, path.name              # ningun modulo del runtime lee la bandera
        assert plugin not in text or path.name == "conftest.py", path.name
    harness = (ROOT / "conftest.py").read_text(encoding="utf-8")
    # conftest.py lo nombra en un comentario y no lo carga, ni lee la capa de la Fase 3
    assert "pytest_plugins" not in harness and "import " + plugin not in harness
    assert "runtime_shadow" not in harness and "runtime_authority" not in harness
    assert getattr(ev.successor_status, "real", None) is None        # esta prueba lee el estado real


#: TD-185: quien puede nombrar la etapa mas nueva por su nombre, y por que. Una prueba que afirma algo de una etapa
#: CONCRETA —su digesto, su estado de certificacion, su posicion en el linaje, que un mecanismo existe solo en sus
#: archivos— tiene que nombrarla: con la indireccion esa afirmacion se volveria una tautologia. Las demas la piden
#: por `test_core_stage.NEWEST`, y por eso la enmienda siguiente no vuelve a costar setenta ediciones.
#: PHASE2_AMENDMENT_5: los archivos de linaje de las enmiendas se eximen POR FORMA y no uno por uno. Cada uno es el
#: registro de SU etapa -su digesto, su estado de certificacion, su posicion- o la reconstruye desde la mas nueva, de
#: modo que nombrarla es exactamente lo que hacen; con la indireccion no podrian afirmar nada. Asi la enmienda
#: siguiente tampoco cuesta una edicion de esta lista.
REGISTRO_DE_ETAPA = r"test_phase2_amendment(_\d+)?_lineage\.py"
#: PHASE2_AMENDMENT_5: y la exencion no se gana sólo por el NOMBRE. El conjunto exento se deriva de los miembros del
#: linaje -- el archivo de linaje de la enmienda N -- y se comprueba que los archivos que encajan en la forma son
#: exactamente esos. Un archivo nuevo bautizado con la forma para esquivar la guarda no queda exento: queda señalado.


def archivos_de_linaje_por_miembro() -> set:
    """Los nombres que los archivos de linaje de las enmiendas tienen que tener, uno por miembro, derivado del linaje."""
    nombres = set()
    for indice, member in enumerate(rs.CORE_LINEAGE):
        if indice == 0:
            continue                                   # el cierre no es una enmienda y no tiene archivo de linaje propio
        sufijo = "" if indice == 1 else f"_{indice}"
        nombres.add(f"test_phase2_amendment{sufijo}_lineage.py")
    return nombres
MOTIVO_POR_FORMA = ("es el archivo de linaje de una enmienda: afirma su digesto, su estado de certificacion y su "
                    "posicion, o la reconstruye desde la mas nueva")
NOMBRAN_LA_ETAPA_CON_MOTIVO = {
    "test_gi_assisted_ventilation_candidate.py": "reconstruye explícitamente A8 desde la enmienda que añadió ventilación asistida, A9, no desde una etapa arbitraria",
    "test_phase2_amendment_5_unset_invariance.py": ("reconstruye el arbol de la etapa ANTERIOR desde el vivo y compara "
                                                    "las dos implementaciones: nombrar la etapa es exactamente lo que hace"),
    "test_phase3_grant_supersession.py": "liga cada concesion a la etapa concreta a la que esta atada",
    "test_phase3_reader_succession.py": "reconstruye los lectores por etapa y nombra la que sello cada uno",
    "test_phase11_cert_triage_analysis.py": ("lee `CORE_AT_AMENDMENT_6_MECHANISM`, la tabla del nucleo tal como "
                                             "estaba en la SEXTA que solo la septima declara; con una octava encima, "
                                             "esa tabla la seguiria declarando la septima y la indireccion apuntaria "
                                             "al sitio equivocado"),
    "test_phase11_view_chain.py": ("comprueba `OWN` y la puerta `_A6Dir` de la septima contra las enmiendas 1 a 6: lo "
                                   "que mide es la reversion de ESA etapa, no la de la mas nueva que haya"),
    "test_bradycardia_line.py": ("comprueba que la conduccion entro al nucleo SOLO por la etapa que la declara, y lo "
                                 "que importa no es que sea la mas nueva sino que sea esa: con una septima enmienda "
                                 "encima, la conduccion la seguiria declarando la sexta"),
}


def test_la_etapa_mas_nueva_se_pide_por_la_indireccion_salvo_motivo_declarado():
    """TD-185, cerrado: al certificar la Enmienda 4 hubo que editar setenta importaciones a mano, una por una, y la
    Enmienda 5 habria obligado a repetirlo entero. Ahora la etapa mas nueva sale de `test_core_stage.NEWEST`, que la
    resuelve desde `CORE_LINEAGE[-1].reversal`; quien la nombra por su nombre lo hace con motivo escrito aqui.

    Se lee el arbol de sintaxis y no el texto: la indireccion nombra la etapa en su propia prosa, como ejemplo de lo
    que sustituye, y eso no es importarla.
    """
    import ast
    from test_core_stage import NEWEST_NAME
    culpables = []
    for path in sorted(ROOT.glob("test_*.py")):
        arbol = ast.parse(path.read_text(encoding="utf-8"))
        nombres = set()
        for node in ast.walk(arbol):
            if isinstance(node, ast.ImportFrom) and node.module:
                nombres.add(node.module)
                nombres.update(f"{node.module}.{alias.name}" for alias in node.names)
            elif isinstance(node, ast.Import):
                nombres.update(alias.name for alias in node.names)
        exento_por_forma = (re.fullmatch(REGISTRO_DE_ETAPA, path.name) is not None
                            and path.name in archivos_de_linaje_por_miembro())
        if NEWEST_NAME in nombres and path.name not in NOMBRAN_LA_ETAPA_CON_MOTIVO and not exento_por_forma:
            culpables.append(path.name)
    assert culpables == [], (
        f"piden la etapa mas nueva por su nombre sin motivo declarado: {culpables}. Usa "
        f"`from test_core_stage import NEWEST as newest`, o anota el motivo en NOMBRAN_LA_ETAPA_CON_MOTIVO")
    # y la lista no se queda con nombres de archivos que ya no existen ni con exenciones que sobran
    for name, motivo in NOMBRAN_LA_ETAPA_CON_MOTIVO.items():
        assert (ROOT / name).exists(), name
        assert motivo and len(motivo) > 20, name
        assert not re.fullmatch(REGISTRO_DE_ETAPA, name), f"{name} ya esta exento por forma: sobra en la lista"
    # y la exencion por forma alcanza a archivos que existen de verdad, no a un patron que ya no corresponde a ninguno
    por_forma = {path.name for path in sorted(ROOT.glob("test_*.py")) if re.fullmatch(REGISTRO_DE_ETAPA, path.name)}
    esperados = archivos_de_linaje_por_miembro()
    assert por_forma == esperados, sorted(por_forma ^ esperados)
    assert len(esperados) >= 4 and len(MOTIVO_POR_FORMA) > 20, sorted(esperados)
    # CONTROL NEGATIVO de la exencion: un nombre que NO es el archivo de linaje de ningun miembro no queda exento,
    # aunque encaje en la forma. Asi la forma no sirve de disfraz para esquivar la guarda.
    assert re.fullmatch(REGISTRO_DE_ETAPA, "test_phase2_amendment_99_lineage.py")
    assert "test_phase2_amendment_99_lineage.py" not in esperados
    # y un nombre parecido que NO encaja en la forma tampoco se exime por casualidad
    for impostor in ("test_phase2_amendment_lineageX.py", "test_phase2_amendment_2_lineage_extra.py",
                     "test_phase3_amendment_2_lineage.py"):
        assert re.fullmatch(REGISTRO_DE_ETAPA, impostor) is None, impostor


def test_no_test_saltea_por_la_bandera_en_vez_de_por_el_estado_del_linaje():
    """La trampa que el ciclo de consolidacion pago: diecisiete archivos se saltaban con `skipif` sobre la BANDERA,
    con la razon «el linaje de la Enmienda 4 todavia es un CANDIDATE». Certificada la enmienda la razon dejo de ser
    cierta y el salto siguio: 219 pruebas se omitian en toda corrida que no declarara la vista previa, la de
    confirmacion incluida, sin que nada lo dijera.

    La condicion de un salto asi es el ESTADO del linaje (`core_lineage_ok()`), que la vista previa ya mueve cuando
    esta activa. La bandera puede nombrarse en la RAZON, para decir como correrlas, y nunca en la condicion.
    """
    flag = "MRS_CORE_CERTIFICATION_PREVIEW"
    culpables = []
    for path in sorted(ROOT.glob("test_*.py")):
        text = path.read_text(encoding="utf-8")
        start = 0
        while True:
            start = text.find("skipif(", start)
            if start < 0:
                break
            end = text.find("reason=", start)
            condition = text[start:end if end > start else start + 400]
            if flag in condition:
                culpables.append(path.name)
            start += 7
    assert culpables == [], (
        f"la condicion del salto mira la bandera en vez del estado del linaje: {sorted(set(culpables))}")


def test_the_preview_upgrades_one_named_candidate_and_nothing_else(monkeypatch):
    """La vista previa, ejercitada a mano: solo CANDIDATE -> CERTIFIED y solo para la version nombrada."""
    import test_core_certification_preview as preview
    monkeypatch.setenv(preview.CORE_CERTIFICATION_PREVIEW_FLAG, "PHASE2_AMENDMENT_3")
    real = ev.successor_status
    session = preview._core_certification_preview.__wrapped__()
    next(session)
    try:
        previewed = ev.successor_status
        assert previewed.real is real
        monkeypatch.setattr(previewed, "real", previewed.real)         # deja el atributo como estaba al salir
        for status in ("NO_RECORD", "RECORD_NOT_BOUND_TO_THE_LINEAGE", "NO_STATUS", "REVOKED",
                       "CERTIFIED_WITHOUT_EVIDENCE", rs.CERTIFIED):
            assert _previewed_with(preview, status, AMENDMENT) == status
        assert _previewed_with(preview, rs.CANDIDATE, AMENDMENT) == rs.CERTIFIED
        other = dataclasses.replace(AMENDMENT, version_id="PHASE2_AMENDMENT_2")
        assert _previewed_with(preview, rs.CANDIDATE, other) == rs.CANDIDATE
    finally:
        next(session, None)
    assert ev.successor_status is real


def _previewed_with(preview, status, entry):
    """Lo que la vista previa devuelve cuando el estado REAL del registro es ``status``."""
    kept = ev.successor_status
    ev.successor_status = lambda _entry: status
    session = preview._core_certification_preview.__wrapped__()
    next(session)
    try:
        return ev.successor_status(entry)
    finally:
        next(session, None)
        ev.successor_status = kept


# Los cuatro controles negativos -------------------------------------------------------------------------

@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_nc1_a_digest_nobody_certified_is_refused(monkeypatch):
    _certified(monkeypatch)
    assert ev.core_lineage_ok() is True                               # el control: con todo en regla, abre
    monkeypatch.setattr(ev, "phase2_digest_now", lambda: "ab" * 32)
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["active_core"] is None
    assert "active_core_in_lineage" in verdict["failed"]



@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_nc2_an_uncertified_successor_is_refused_and_only_its_status_decides(monkeypatch):
    monkeypatch.setattr(ev, "successor_status", lambda entry: rs.CANDIDATE)
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["failed"] == ["active_core_certified"]
    monkeypatch.setattr(ev, "successor_status", lambda entry: rs.CERTIFIED)
    assert ev.core_lineage_ok() is True
    for other in ("NO_STATUS", "NO_RECORD", "certified", "", "RECORD_NOT_BOUND_TO_THE_LINEAGE"):
        monkeypatch.setattr(ev, "successor_status", lambda entry, value=other: value)
        assert ev.core_lineage_ok() is False, other


def test_nc2b_a_record_certifies_only_the_digest_it_states(tmp_path, monkeypatch):
    record = _record()
    record["certification"] = _evidence()
    honest = tmp_path / "honest.json"
    honest.write_text(json.dumps(record), encoding="utf-8")
    assert ev.successor_status(dataclasses.replace(AMENDMENT, record=str(honest))) == rs.CERTIFIED
    for mutate in (lambda r: r["amended"].update(core_digest="0" * 64),
                   lambda r: r.update(amendment="SOMETHING_ELSE"),
                   lambda r: r["historical_closure"].update(phase2_digest="0" * 64),
                   lambda r: r["historical_closure"].update(head="0" * 40)):
        forged = json.loads(json.dumps(record))
        mutate(forged)
        path = tmp_path / "forged.json"
        path.write_text(json.dumps(forged), encoding="utf-8")
        assert ev.successor_status(dataclasses.replace(AMENDMENT, record=str(path))) == \
            "RECORD_NOT_BOUND_TO_THE_LINEAGE"
    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")
    assert ev.successor_status(dataclasses.replace(AMENDMENT, record=str(tmp_path / "broken.json"))) == "NO_RECORD"


@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_nc3_a_valid_certified_successor_does_not_hide_a_broken_historical_closure(monkeypatch):
    _certified(monkeypatch)
    assert ev.core_lineage_ok() is True
    monkeypatch.setitem(a3.CORE_AT_AMENDMENT_2, "clinical_core/derived.py", "0" * 64)   # la reversion ya no prueba
    ev.core_lineage_cache_clear()
    verdict = ev.core_lineage_verdict()
    assert verdict["active_core_in_lineage"] and verdict["active_core_certified"]
    assert verdict["ok"] is False and "historical_closure_verifies" in verdict["failed"]


def test_nc3b_a_tampered_closure_record_fails_closed(tmp_path, monkeypatch):
    _certified(monkeypatch)
    tampered = json.loads(a1.CLOSURE_RECORD.read_text(encoding="utf-8"))
    tampered["sources"]["clinical_core/derived.py"] = "0" * 64
    path = tmp_path / "closure.json"
    path.write_text(json.dumps(tampered), encoding="utf-8")
    monkeypatch.setattr(a1, "CLOSURE_RECORD", path)
    ev.core_lineage_cache_clear()
    with pytest.raises(AssertionError):
        a1.closure_sources()
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and "historical_closure_verifies" in verdict["failed"]


def test_nc3c_an_undeclared_change_to_the_core_breaks_the_reversal():
    """La prueba de reversion solo acepta lo declarado: una linea de mas y el archivo ya no es el del cierre."""
    live = a3._live_text("clinical_core/derived.py")
    assert a3.proved("clinical_core/derived.py", live) is True
    assert a3.proved("clinical_core/derived.py", live + "\nUNDECLARED = 1\n") is False
    assert a3.proved("clinical_core/derived.py", live.replace("share * delta", "share * share * delta")) is False
    # and a change INSIDE a declared insertion is not the declared insertion either
    assert "_amendment_3.tone_factor(" in live
    assert a3.proved("clinical_core/derived.py", live.replace("_amendment_3.tone_factor(", "2.0 * _amendment_3.tone_factor(")) is False



def test_nc4b_a_lineage_entry_that_does_not_match_the_files_is_not_the_active_core(monkeypatch):
    _certified(monkeypatch)
    stale = dataclasses.replace(AMENDMENT, digest="ef" * 32)
    monkeypatch.setattr(rs, "CORE_LINEAGE", (CLOSURE, FIRST, SECOND, stale))
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["active_core"] is None


def test_nc2c_one_word_is_not_a_promotion(tmp_path):
    """CERTIFIED vale solo con la evidencia de la certificacion: el digesto certificado, el commit candidato, una
    suite completa sin fallos ni errores y regresiones sin fallos. (Observacion de la revision adversarial.)"""
    assert ev.successor_status(_record_at(tmp_path, "full.json", certification=_evidence())) == rs.CERTIFIED
    lacking = [{"status": rs.CERTIFIED},
               _evidence(certified_core_digest="0" * 64), _evidence(certified_core_digest=None),
               _evidence(candidate_head="abc"), _evidence(candidate_head=None), _evidence(candidate_head="g" * 40),
               _evidence(full_suite={"tests": 11000, "failures": 1, "errors": 0}),
               _evidence(full_suite={"tests": 11000, "failures": 0, "errors": 3}),
               _evidence(full_suite={"tests": 0, "failures": 0, "errors": 0}),
               _evidence(full_suite={"tests": 11000, "errors": 0}),
               _evidence(full_suite={"tests": True, "failures": False, "errors": False}),
               _evidence(full_suite="11000 passed"), _evidence(full_suite=None),
               _evidence(regressions={"passed": 12, "failed": 1}), _evidence(regressions={"passed": 0, "failed": 0}),
               _evidence(regressions=None)]
    for number, block in enumerate(lacking):
        entry = _record_at(tmp_path, f"lacking{number}.json", certification=block)
        assert ev.successor_status(entry) == "CERTIFIED_WITHOUT_EVIDENCE", block
    # y solo CERTIFIED exige evidencia: los demas estados se leen tal cual, y ninguno abre la compuerta
    for status in (rs.CANDIDATE, "REVOKED", " CERTIFIED", "certified"):
        assert ev.successor_status(_record_at(tmp_path, "other.json", certification={"status": status})) == status



def test_nc2e_the_gate_answers_no_when_the_verdict_cannot_be_computed(monkeypatch):
    def broken():
        raise RuntimeError("no verdict")
    monkeypatch.setattr(ev, "core_lineage_verdict", broken)
    assert ev.core_lineage_ok() is False
    assert ev.core_lineage_reason() == "the common core lineage could not be evaluated"



def test_nc5_an_entry_is_not_the_root_because_it_names_no_parent(monkeypatch):
    """Hallazgo MEDIO de la revision adversarial: "certificado por construccion" se decidia por ``parent is None``.
    Una entrada sin padre con el digesto vivo quedaba certificada sin registro. La unica raiz es el cierre."""
    rogue = rs.CoreVersion("ROGUE_ROOT", None, AMENDMENT.digest, "docs/revision/NO_SUCH_RECORD.json",
                           reversal="clinical_core.amendment_3")
    for certified_by_record in (False, True):
        if certified_by_record:
            _certified(monkeypatch)                      # ni siquiera con un registro que dijera CERTIFIED
        for lineage in ((CLOSURE, FIRST, SECOND, rogue), (rogue, CLOSURE, AMENDMENT), (CLOSURE, FIRST, SECOND, rogue, AMENDMENT),
                        (CLOSURE, FIRST, SECOND, AMENDMENT, dataclasses.replace(rogue, digest="ab" * 32))):
            monkeypatch.setattr(rs, "CORE_LINEAGE", lineage)
            ev.core_lineage_cache_clear()
            verdict = ev.core_lineage_verdict()
            assert verdict["ok"] is False and verdict["status"] == "LINEAGE_MALFORMED", lineage
            assert verdict["active_core"] is None and "active_core_in_lineage" in verdict["failed"]
            assert ev.core_lineage_ok() is False


MALFORMED = {
    "duplicate_digest": lambda: (CLOSURE, FIRST, SECOND, AMENDMENT, dataclasses.replace(AMENDMENT, version_id="PHASE2_AMENDMENT_4",
                                                                                 parent="PHASE2_AMENDMENT_3")),
    "duplicate_version": lambda: (CLOSURE, FIRST, SECOND, AMENDMENT, dataclasses.replace(AMENDMENT, digest="ab" * 32)),
    "orphan_parent": lambda: (CLOSURE, FIRST, SECOND, dataclasses.replace(AMENDMENT, parent="PHASE2_AMENDMENT_0")),
    "parent_listed_later": lambda: (CLOSURE, FIRST, SECOND, dataclasses.replace(AMENDMENT, parent="LATER"),
                                    rs.CoreVersion("LATER", "PHASE2_CLOSURE", "cd" * 32, AMENDMENT.record,
                                                   reversal=AMENDMENT.reversal)),
    "successor_without_reversal": lambda: (CLOSURE, FIRST, SECOND, dataclasses.replace(AMENDMENT, reversal=None)),
    "root_restated_with_the_live_digest": lambda: (dataclasses.replace(CLOSURE, digest=AMENDMENT.digest),),
    "root_restated_with_another_head": lambda: (dataclasses.replace(CLOSURE, head="0" * 40), AMENDMENT),
    "root_with_a_reversal": lambda: (dataclasses.replace(CLOSURE, reversal="clinical_core.amendment_3"), AMENDMENT),
    "root_renamed": lambda: (dataclasses.replace(CLOSURE, version_id="PHASE2_AMENDMENT_3"),),
    "no_root": lambda: (AMENDMENT,),
    "empty": lambda: (),
    "a_mutable_list": lambda: [CLOSURE, AMENDMENT],
}


@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
@pytest.mark.parametrize("label", sorted(MALFORMED))
def test_nc5b_a_malformed_lineage_is_refused_whole(monkeypatch, label):
    _certified(monkeypatch)
    assert ev.core_lineage_ok() is True                  # el linaje real, con el mismo estado forzado, si vale
    monkeypatch.setattr(rs, "CORE_LINEAGE", MALFORMED[label]())
    ev.core_lineage_cache_clear()
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["status"] == "LINEAGE_MALFORMED" and verdict["active_core"] is None
    assert ev.core_lineage_ok() is False


def test_the_real_lineage_is_well_formed_and_only_the_closure_is_its_root():
    assert ev._lineage_well_formed() is True
    assert ev._is_the_historical_root(CLOSURE) is True and ev._is_the_historical_root(AMENDMENT) is False
    assert ev._is_the_historical_root(dataclasses.replace(CLOSURE)) is False      # una copia no es la entrada


def test_nc3d_a_duplicated_declared_insertion_does_not_reverse():
    """Cada insercion declarada debe aparecer exactamente una vez: dos veces no es el archivo declarado."""
    for relative in sorted(a3.REVERSAL):
        live = a3._live_text(relative)
        for hunk, _before in a3.REVERSAL[relative]:
            assert live.count(hunk) == 1
            assert a3.proved(relative, live + "\n" + hunk) is False
            assert a3.proved(relative, live.replace(hunk, "")) is False


def test_nc3e_a_moved_declared_insertion_is_not_the_certified_successor(monkeypatch):
    """Every hunk this stage declares is anchored on the closure's own context (none is a pure insertion), so relocating
    one is not even a reconstruction of the predecessor: the reversal does not prove it. And a tree whose digest moved
    is not the lineage's core, whatever it reconstructs."""
    _certified(monkeypatch)
    assert all(before != "" for pairs in a3.REVERSAL.values() for _, before in pairs)
    for relative, pairs in sorted(a3.REVERSAL.items()):
        live = a3._live_text(relative)
        for hunk, _ in pairs:
            moved = live.replace(hunk, "") + hunk
            assert moved != live and a3.proved(relative, moved) is False, (relative, hunk[:60])
    relative = "clinical_core/derived.py"
    moved = a3._live_text(relative) + "\n# a moved line\n"
    sources = a3.live_core_sources()
    sources[relative] = __import__("hashlib").sha256(moved.encode("utf-8")).hexdigest()
    tampered_digest = a1.core_digest(sources)
    assert tampered_digest != AMENDMENT.digest
    monkeypatch.setattr(ev, "phase2_digest_now", lambda: tampered_digest)
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["status"] == "NOT_IN_THE_LINEAGE"






def test_every_import_time_copy_of_a_live_listing_is_declared_by_the_stage():
    """A closed package that took a copy of the parameter registry at import still lists this stage's reader: the stage's views
    drop the name from the live listing at its root and from the copies it declares, and from nothing else."""
    import importlib
    import pkgutil
    import sys

    import clinical_core
    from clinical_core import derived as dv
    for info in pkgutil.iter_modules(clinical_core.__path__):
        importlib.import_module(f"clinical_core.{info.name}")
    new, found = a3.NEW_PROFILE_FIELD, set()
    assert new == "vasoconstrictor_support_to_tone_gain"
    for name, module in sorted(sys.modules.items()):
        if not name.startswith("clinical_core") or name == "clinical_core.amendment_3":
            continue
        for attribute, value in list(vars(module).items()):
            if isinstance(value, dict) and new in value:
                if value is dv.PARAMETERS or value is dv.CoreProfile.__dataclass_fields__:
                    continue
                found.add((name.rsplit(".", 1)[-1], attribute))
            elif isinstance(value, (tuple, list, set, frozenset)):
                assert not any(item == new or getattr(item, "name", None) == new for item in value), (name, attribute)
    # every such copy is reached by the stage's registry scan (``PARAMETERS``) or by the first amendment's declared list
    assert {attribute for _, attribute in found} <= {"PARAMETERS", "P2T3_PARAMETERS"}, found
    with a3.closure_view(), succession.historical_reader_view():
        for module_name, attribute in sorted(found):
            held = getattr(importlib.import_module(f"clinical_core.{module_name}"), attribute)
            assert new not in held, (module_name, attribute)
