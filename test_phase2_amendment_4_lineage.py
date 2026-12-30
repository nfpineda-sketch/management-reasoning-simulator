"""PHASE2_AMENDMENT_4: el linaje certificado del nucleo y la compuerta de digesto del runtime, sobre el nucleo VIVO.

(Las pruebas de la compuerta sobre el nucleo vivo pasaron de la primera enmienda a la segunda, de la segunda a la
tercera y ahora aqui. Cada archivo anterior conserva lo que es de SU sucesor, leido sobre SU arbol por una fixture
de modulo.)

El cuarto sucesor esta CERTIFIED desde el 2026-12-20: el cierre historico verifica a traves de el, los archivos
recalculan a su digesto por su propia definicion, es miembro del linaje, y la compuerta lo ACEPTA porque su registro
dice CERTIFIED y ese registro carga su propia evidencia. La prueba del estado sigue leyendo el registro, no una
constante, y por eso sirvio sin cambios mientras estuvo CANDIDATE y sigue sirviendo ahora.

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
from clinical_core import amendment_1 as a1
from clinical_core import amendment_2 as a2
from clinical_core import amendment_3 as a3
from clinical_core import amendment_4 as a4

pytestmark = pytest.mark.real_core_lineage
ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_4.json"
CLOSURE, FIRST, SECOND, THIRD = rs.CORE_LINEAGE[0], rs.CORE_LINEAGE[1], rs.CORE_LINEAGE[2], rs.CORE_LINEAGE[3]
# PHASE2_AMENDMENT_5 (adaptación declarada, 2026-12-21): esta enmienda deja de ser el último miembro del linaje al
# abrirse la quinta, así que se nombra por su POSICIÓN y no por «el último». Lo que el archivo protege no cambia: lo
# que la CUARTA enmienda dejó, leído sobre SU árbol por la fixture de abajo, igual que el archivo de la tercera lo
# hace desde que ésta se abrió.
AMENDMENT = rs.CORE_LINEAGE[4]
# PHASE2_AMENDMENT_5 (adaptación declarada, 2026-12-21): las pruebas del MECANISMO de la compuerta —qué rechaza, qué
# dice el motivo, qué hace con un registro de forma equivocada— hablan del núcleo VIVO, que desde la apertura de la
# quinta ya no es esta enmienda. Se nombra por el linaje y no por una constante, así que la enmienda siguiente no
# vuelve a romperlas. Lo que protegen no cambia: el mecanismo, no la etapa.
LIVE = rs.CORE_LINEAGE[-1]
EARLIER_THAN_LIVE = rs.CORE_LINEAGE[:-1]


def _live_record() -> dict:
    """El registro del núcleo VIVO, que es de quien hablan las pruebas del mecanismo de la compuerta."""
    return json.loads((ROOT / LIVE.record).read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def _fourth_amendment_tree(request):
    """PHASE2_AMENDMENT_5: este archivo prueba lo que la CUARTA enmienda dejó, así que lee el árbol tal como ella lo
    dejó —las inserciones de la quinta etapa revertidas y sus campos de perfil y sus archivos ocultos—. El árbol vivo
    tiene sus propias pruebas, en el archivo de la quinta."""
    # *[2026-12-29, `TD-690`, FD-A7-17]* No se instala para las pruebas marcadas `live_core_tree`, cuyo asunto es el
    # núcleo VIVO —la compuerta del linaje y el veredicto del cierre— y no el árbol de esta enmienda. Por qué, medido:
    # una vista histórica compone sobre la etapa activa y DISTORSIONA lo que la cadena responde (bajo ella el accesor de
    # la etapa activa recomputa el digesto de su PREDECESORA, y la guarda del cierre informa `touched: [15 archivos]`),
    # así que una pregunta sobre el árbol vivo hecha bajo la vista no habla de lo que dice hablar. Lo que lee el árbol de
    # ESTA enmienda no cambia en nada: sigue bajo la vista, prueba por prueba.
    if request.node.get_closest_marker("live_core_tree"):
        yield
        return
    # PHASE2_AMENDMENT_6: el árbol se le pide a la etapa MÁS NUEVA, resuelta desde el linaje (TD-185), y no a una
    # etapa nombrada: así la enmienda siguiente no vuelve a romper esta línea, que es justo lo que pasó al abrir la
    # sexta, cuando esto decía `amendment_5` y la cadena se quedaba un peldaño corta.
    from test_core_stage import NEWEST as newest
    with pytest.MonkeyPatch.context() as patch:
        newest.amendment_4_tree(patch)
        # MEDIDO y descartado: recortar aquí el linaje a sus cuatro miembros parecía «el árbol como lo dejó la
        # cuarta», y rompe más de lo que arregla — el núcleo VIVO deja de ser miembro y el motivo del rechazo pasa a
        # decir NOT_IN_THE_LINEAGE, que es otra cosa. El linaje vive fuera del núcleo y no entra en la reversión: lo
        # que se recorta es el ÁRBOL DE FUENTES, y las pruebas del mecanismo de la compuerta nombran el núcleo vivo.
        ev.core_lineage_cache_clear()
        yield
        ev.core_lineage_cache_clear()
EARLIER = (CLOSURE, FIRST, SECOND, THIRD)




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


@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_the_real_gate_follows_the_recorded_status_and_nothing_else():
    status = _live_record()["certification"]["status"]
    assert status in (rs.CANDIDATE, rs.CERTIFIED)
    verdict = ev.core_lineage_verdict()
    assert verdict["active_core"] == LIVE.version_id and verdict["status"] == status
    assert verdict["historical_closure_verifies"] and verdict["active_core_in_lineage"]
    assert verdict["active_core_recomputes"]
    if status == rs.CANDIDATE:
        assert verdict["ok"] is False and verdict["failed"] == ["active_core_certified"]
        assert ev.core_lineage_ok() is False
    else:
        assert verdict["ok"] is True and verdict["failed"] == []


def test_an_artifact_names_the_core_that_produced_it_beside_the_closure_it_roots_at():
    versions = rs.versions()
    assert versions["phase2_closure_head"] == rs.PHASE2_CLOSURE_HEAD and versions["phase2_digest"] == rs.PHASE2_DIGEST
    assert versions["core_version"] == LIVE.version_id
    assert versions["core_digest"] == ev.phase2_digest_now() == LIVE.digest != rs.PHASE2_DIGEST


@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_nc1b_writing_a_digest_into_the_lineage_does_not_authorize_it(monkeypatch):
    """Una entrada nueva con el digesto vivo, sin registro que la certifique: miembro, y rechazada."""
    rogue = rs.CoreVersion("ROGUE_VERSION", "PHASE2_CLOSURE", LIVE.digest,
                           "docs/revision/NO_SUCH_RECORD.json", reversal=LIVE.reversal)
    monkeypatch.setattr(rs, "CORE_LINEAGE", (*EARLIER_THAN_LIVE, rogue))
    verdict = ev.core_lineage_verdict()
    assert verdict["active_core_in_lineage"] is True and verdict["status"] == "NO_RECORD"
    assert verdict["ok"] is False and verdict["failed"] == ["active_core_certified"]
    # y tampoco si apunta al registro de OTRA version: el registro no esta ligado a esta entrada
    borrowed = dataclasses.replace(rogue, record=LIVE.record)
    monkeypatch.setattr(rs, "CORE_LINEAGE", (*EARLIER_THAN_LIVE, borrowed))
    assert ev.core_lineage_verdict()["status"] == "RECORD_NOT_BOUND_TO_THE_LINEAGE"
    assert ev.core_lineage_ok() is False


@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_nc4_the_successor_must_recompute_by_its_own_definition_too(monkeypatch):
    _certified(monkeypatch)
    assert ev.core_lineage_ok() is True
    from test_core_stage import NEWEST as _live_stage
    monkeypatch.setattr(_live_stage, "amended_core_digest_now", lambda: "cd" * 32)
    ev.core_lineage_cache_clear()        # los archivos no cambiaron: la definicion si, y la cache es por archivos
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["failed"] == ["active_core_recomputes"]


@pytest.mark.parametrize("shape", [[], "CERTIFIED", 7, None, {"amended": "x"}, {"certification": "CERTIFIED"},
                                   {"certification": ["CERTIFIED"]}, {"historical_closure": []},
                                   {"certification": {"status": ["CERTIFIED"]}},
                                   {"certification": {"status": True}}])
@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_nc2d_a_record_of_the_wrong_shape_is_a_refusal_and_never_a_raise(tmp_path, monkeypatch, shape):
    """JSON valido de otra forma: antes lanzaba dentro de la compuerta (revision adversarial). Ahora rechaza."""
    if isinstance(shape, dict):
        record = _live_record()
        record.update(shape)
    else:
        record = shape
    path = tmp_path / "shape.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    entry = dataclasses.replace(LIVE, record=str(path))
    assert ev.successor_status(entry) in ("NO_RECORD", "RECORD_NOT_BOUND_TO_THE_LINEAGE", "NO_STATUS")
    monkeypatch.setattr(rs, "CORE_LINEAGE", (*EARLIER_THAN_LIVE, entry))
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["failed"] == ["active_core_certified"]
    assert ev.core_lineage_ok() is False


@pytest.mark.live_core_tree       # TD-690: el asunto es el nucleo VIVO (la compuerta del linaje), no el arbol de esta enmienda
def test_the_refusal_says_what_failed_and_not_that_the_closure_moved(monkeypatch):
    """Con el sucesor sin certificar el cierre SI recalcula: el motivo no puede decir lo contrario."""
    monkeypatch.setattr(ev, "successor_status", lambda entry: rs.CANDIDATE)
    reason = ev.core_lineage_reason()
    assert LIVE.version_id in reason and "CANDIDATE" in reason and "active_core_certified" in reason
    assert "does not recompute" not in reason
    monkeypatch.setattr(ev, "successor_status", lambda entry: rs.CERTIFIED)
    assert ev.core_lineage_reason() == ""
    monkeypatch.setitem(a4.CORE_AT_AMENDMENT_3, "clinical_core/derived.py", "0" * 64)
    ev.core_lineage_cache_clear()
    assert ev.core_lineage_reason() == "the Phase-2 closure digest does not recompute"
    monkeypatch.setattr(ev, "phase2_digest_now", lambda: "ab" * 32)
    assert "not a member of the certified core lineage" in ev.core_lineage_reason()
    source = (ROOT / "runtime_authority.py").read_text(encoding="utf-8")
    assert "ev.core_lineage_reason()" in source and '"the Phase-2 closure digest does not recompute"' not in source



def _modulos_de_enmienda_y_conftest() -> frozenset:
    """Los modulos que SI pueden nombrar la vista, derivados del linaje y no de una lista escrita a mano.

    Cada ``amendment_N.py`` define su propia ``closure_view`` para reconstruir el cierre: abrirla es su trabajo. La
    enumeracion literal de los nombres se quedo corta al abrir la septima enmienda y la guarda cayo sobre
    ``amendment_7.py``, que no es un modulo del runtime sino otro miembro del linaje. Derivarla del linaje cierra esa
    clase de defecto en vez de ese caso: una enmienda nueva queda exenta cuando entra en ``CORE_LINEAGE``, y un
    ``amendment_*.py`` que NADIE declare en el linaje sigue cayendo bajo la guarda, que es lo que protege.
    """
    nombres = {"conftest.py"}
    for indice, _member in enumerate(rs.CORE_LINEAGE):
        if indice == 0:
            continue                                   # el cierre no es una enmienda y no tiene modulo propio
        nombres.add(f"amendment_{indice}.py")
    return frozenset(nombres)

def test_no_runtime_module_enters_the_closure_view():
    """La vista es de lectura y para paquetes cerrados: dentro de ella un perfil con fraccion declarada perderia
    la fraccion al copiarse (limite declarado). Por eso nada fuera de las pruebas la abre: la compuerta usa
    ``historical_closure_verifies``, que no instala ninguna vista."""
    for path in sorted(ROOT.glob("*.py")) + sorted((ROOT / "clinical_core").rglob("*.py")):
        if path.name.startswith("test_") or path.name in _modulos_de_enmienda_y_conftest():
            continue
        text = path.read_text(encoding="utf-8")
        assert "closure_view" not in text and "amendment_1 as" not in text and "import amendment_1" not in text, path.name
    from clinical_core import closure_guard as cg, derived as dv
    before = (cg._live, dv.PARAMETERS, dv.CoreProfile.__dataclass_fields__, dv.CoreProfile.__repr__)
    ev.core_lineage_cache_clear()
    a4.historical_closure_verifies(), a4.amendment_3_verifies(), ev.core_lineage_verdict(), rs.active_core()
    assert (cg._live, dv.PARAMETERS, dv.CoreProfile.__dataclass_fields__, dv.CoreProfile.__repr__) == before
