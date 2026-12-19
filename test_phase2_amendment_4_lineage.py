"""PHASE2_AMENDMENT_4: el linaje certificado del nucleo y la compuerta de digesto del runtime, sobre el nucleo VIVO.

(Las pruebas de la compuerta sobre el nucleo vivo pasaron de la primera enmienda a la segunda, de la segunda a la
tercera y ahora aqui. Cada archivo anterior conserva lo que es de SU sucesor, leido sobre SU arbol por una fixture
de modulo.)

Hoy el cuarto sucesor esta CANDIDATE, no certificado, y estas pruebas afirman exactamente eso: el cierre historico
verifica a traves de el, los archivos recalculan a su digesto por su propia definicion, es miembro del linaje, y la
compuerta lo RECHAZA porque su registro todavia no dice CERTIFIED. Cuando ese registro se promueva, la unica
condicion que falta pasara a cumplirse y la prueba del estado seguira leyendo el registro, no una constante.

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
AMENDMENT = rs.CORE_LINEAGE[-1]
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


def test_the_real_gate_follows_the_recorded_status_and_nothing_else():
    status = _record()["certification"]["status"]
    assert status in (rs.CANDIDATE, rs.CERTIFIED)
    verdict = ev.core_lineage_verdict()
    assert verdict["active_core"] == "PHASE2_AMENDMENT_4" and verdict["status"] == status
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
    assert versions["core_version"] == "PHASE2_AMENDMENT_4"
    assert versions["core_digest"] == ev.phase2_digest_now() == AMENDMENT.digest != rs.PHASE2_DIGEST


def test_nc1b_writing_a_digest_into_the_lineage_does_not_authorize_it(monkeypatch):
    """Una entrada nueva con el digesto vivo, sin registro que la certifique: miembro, y rechazada."""
    rogue = rs.CoreVersion("ROGUE_VERSION", "PHASE2_CLOSURE", AMENDMENT.digest,
                           "docs/revision/NO_SUCH_RECORD.json", reversal="clinical_core.amendment_4")
    monkeypatch.setattr(rs, "CORE_LINEAGE", (*EARLIER, rogue))
    verdict = ev.core_lineage_verdict()
    assert verdict["active_core_in_lineage"] is True and verdict["status"] == "NO_RECORD"
    assert verdict["ok"] is False and verdict["failed"] == ["active_core_certified"]
    # y tampoco si apunta al registro de OTRA version: el registro no esta ligado a esta entrada
    borrowed = dataclasses.replace(rogue, record=AMENDMENT.record)
    monkeypatch.setattr(rs, "CORE_LINEAGE", (*EARLIER, borrowed))
    assert ev.core_lineage_verdict()["status"] == "RECORD_NOT_BOUND_TO_THE_LINEAGE"
    assert ev.core_lineage_ok() is False


def test_nc4_the_successor_must_recompute_by_its_own_definition_too(monkeypatch):
    _certified(monkeypatch)
    assert ev.core_lineage_ok() is True
    monkeypatch.setattr(a4, "amended_core_digest_now", lambda: "cd" * 32)
    ev.core_lineage_cache_clear()        # los archivos no cambiaron: la definicion si, y la cache es por archivos
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["failed"] == ["active_core_recomputes"]


@pytest.mark.parametrize("shape", [[], "CERTIFIED", 7, None, {"amended": "x"}, {"certification": "CERTIFIED"},
                                   {"certification": ["CERTIFIED"]}, {"historical_closure": []},
                                   {"certification": {"status": ["CERTIFIED"]}},
                                   {"certification": {"status": True}}])
def test_nc2d_a_record_of_the_wrong_shape_is_a_refusal_and_never_a_raise(tmp_path, monkeypatch, shape):
    """JSON valido de otra forma: antes lanzaba dentro de la compuerta (revision adversarial). Ahora rechaza."""
    if isinstance(shape, dict):
        record = _record()
        record.update(shape)
    else:
        record = shape
    path = tmp_path / "shape.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    entry = dataclasses.replace(AMENDMENT, record=str(path))
    assert ev.successor_status(entry) in ("NO_RECORD", "RECORD_NOT_BOUND_TO_THE_LINEAGE", "NO_STATUS")
    monkeypatch.setattr(rs, "CORE_LINEAGE", (*EARLIER, entry))
    verdict = ev.core_lineage_verdict()
    assert verdict["ok"] is False and verdict["failed"] == ["active_core_certified"]
    assert ev.core_lineage_ok() is False


def test_the_refusal_says_what_failed_and_not_that_the_closure_moved(monkeypatch):
    """Con el sucesor sin certificar el cierre SI recalcula: el motivo no puede decir lo contrario."""
    monkeypatch.setattr(ev, "successor_status", lambda entry: rs.CANDIDATE)
    reason = ev.core_lineage_reason()
    assert "PHASE2_AMENDMENT_4" in reason and "CANDIDATE" in reason and "active_core_certified" in reason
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


def test_no_runtime_module_enters_the_closure_view():
    """La vista es de lectura y para paquetes cerrados: dentro de ella un perfil con fraccion declarada perderia
    la fraccion al copiarse (limite declarado). Por eso nada fuera de las pruebas la abre: la compuerta usa
    ``historical_closure_verifies``, que no instala ninguna vista."""
    for path in sorted(ROOT.glob("*.py")) + sorted((ROOT / "clinical_core").rglob("*.py")):
        if path.name.startswith("test_") or path.name in ("amendment_1.py", "amendment_2.py", "amendment_3.py", "amendment_4.py", "conftest.py"):
            continue
        text = path.read_text(encoding="utf-8")
        assert "closure_view" not in text and "amendment_1 as" not in text and "import amendment_1" not in text, path.name
    from clinical_core import closure_guard as cg, derived as dv
    before = (cg._live, dv.PARAMETERS, dv.CoreProfile.__dataclass_fields__, dv.CoreProfile.__repr__)
    ev.core_lineage_cache_clear()
    a4.historical_closure_verifies(), a4.amendment_3_verifies(), ev.core_lineage_verdict(), rs.active_core()
    assert (cg._live, dv.PARAMETERS, dv.CoreProfile.__dataclass_fields__, dv.CoreProfile.__repr__) == before
