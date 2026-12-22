"""El registro del cierre es reproducible, y ningún registro anterior se reescribe.

Lo que protege: que el registro almacenado sea exactamente lo que el código produce hoy; que el escritor **se
niegue** a sobrescribir un registro existente con contenido distinto, porque un registro generado es inmutable; y
que los digestos de las fuentes generadoras viajen dentro del registro, de modo que un cambio de código se note en
vez de envejecer en silencio.

Lo que no protege: ninguna cifra del registro está aprobada clínicamente, y el registro no concede nada.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

from test_lineage_gate import lineage_gate  # noqa: F401  (el portón del linaje, evaluado en la corrida)

import pytest

import test_gi_closure_record as rec


def test_a1_el_registro_almacenado_es_el_que_el_codigo_produce():
    assert rec.RECORD_PATH.exists(), "falta el registro del cierre"
    assert rec.stored() == json.loads(json.dumps(rec.body(), default=str))


def test_a2_los_digestos_de_las_fuentes_viajan_dentro_y_son_los_del_arbol():
    stored = rec.stored()["generating_files"]
    assert set(stored) == set(rec.GENERATING_FILES)
    for name, digest in stored.items():
        actual = hashlib.sha256(pathlib.Path(name).read_bytes()).hexdigest()
        assert digest == actual, name


def test_a3_el_escritor_se_niega_a_sobrescribir_con_contenido_distinto(tmp_path):
    target = tmp_path / "record.json"
    target.write_text("{}\n", encoding="utf-8")
    with pytest.raises(RuntimeError):
        rec.write(target)


def test_a4_el_registro_no_reescribe_ninguno_anterior():
    """Se añade uno nuevo; los sellados de `docs/revision/` no se tocan, y el propio registro lo dice."""
    assert rec.RECORD_PATH.name not in ("PHASE2_AMENDMENT_5.json", "PHASE3_GI_STAGE_3B_REVIEW_SET_SUCCESSOR_2.json")
    assert "no record of docs/revision/ is rewritten" in rec.stored()["not_claimed"]


def test_a6_el_sucesor_nombra_a_la_primera_representacion_y_la_primera_sigue_intacta():
    """El contrato de versionado: la primera se queda byte por byte y el sucesor la nombra con su digesto."""
    said = rec.stored()["supersedes"]
    assert said["record_id"] == rec.FIRST_ID
    assert said["path"] == str(rec.FIRST_PATH)
    assert rec.FIRST_PATH.exists()
    assert said["sha256"] == hashlib.sha256(rec.FIRST_PATH.read_bytes()).hexdigest()
    assert "stays byte for byte" in said["why"]
    assert "no trajectory, no magnitude and no verdict changed" in said["nothing_clinical_moved"]


def test_a7_la_primera_representacion_no_es_la_vigente_y_su_codigo_ya_no_coincide():
    """Por qué hay un sucesor: el digesto del código generador que la primera lleva ya no es el del árbol. Eso es
    exactamente lo que el contrato pide que ocurra, en vez de corregir la primera en su sitio."""
    first = json.loads(rec.FIRST_PATH.read_text(encoding="utf-8"))
    assert first["record_id"] == rec.FIRST_ID
    actual = hashlib.sha256(pathlib.Path("test_gi_full_regeneration.py").read_bytes()).hexdigest()
    assert first["generating_files"]["test_gi_full_regeneration.py"] != actual
    assert rec.stored()["generating_files"]["test_gi_full_regeneration.py"] == actual


def test_a8_el_sucesor_lleva_la_integridad_y_la_coherencia_del_control_de_la_fuente():
    said = rec.stored()["full_regeneration"]
    assert said["integrity"]["every_duplicate_is_declared"] is True
    assert said["source_control_coherence"]["violations"] == 0
    assert said["source_control_coherence"]["trajectories"] == 10


def test_a5_el_registro_no_concede_nada():
    stored = rec.stored()
    assert stored["clinically_approved"] is False
    assert stored["C-D6_gate"]["gate_is_off_by_default"] is True
    assert stored["full_regeneration"]["violations"] == 0
