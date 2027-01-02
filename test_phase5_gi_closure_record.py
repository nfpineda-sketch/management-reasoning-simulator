"""El registro del cierre es un registro del contrato: sellado, indexado y reproducible.

Lo que protege:
  * que el registro almacenado sea exactamente lo que el código produce hoy, bytes incluidos;
  * que sea un registro **del contrato** —bloque de procedencia, huella del código generador, digesto de los datos de
    origen y sello— y no un JSON suelto en `docs/revision/`;
  * que esté **en el índice** con sus bytes fijados, y que el índice entero siga sin problemas: eso es lo que impide
    que un registro aparezca o cambie sin que nadie lo vea;
  * que el escritor **se niegue** a sobrescribirlo con otros bytes, porque un registro generado es inmutable;
  * que no reescriba ningún registro anterior ni mueva ninguna fijación legada.

Lo que no protege: ninguna cifra del registro está aprobada clínicamente, y el registro no concede nada.
"""
from __future__ import annotations

import json

from test_lineage_gate import lineage_gate  # noqa: F401  (el portón del linaje, evaluado en la corrida)

import pytest

import historical_records as hr
import test_gi_closure_record as rec


@pytest.fixture(scope="module")
def original_closure_reproduced():
    from test_core_stage import replay_record_tests
    replay_record_tests("docs/revision/PHASE5_GI_CLOSURE.json",
                        "eb9c5cf89818266f2b5839e6c4e7b8fe0b1dcab0",
                        ("test_phase5_gi_closure_record.py::test_a1_el_registro_almacenado_es_el_que_el_codigo_produce",
                         "test_phase5_gi_closure_record.py::test_a3_la_huella_del_codigo_generador_es_la_del_arbol"),
                        preview="PHASE2_AMENDMENT_5")
    return True


def test_a1_el_registro_almacenado_es_el_que_el_codigo_produce(original_closure_reproduced):
    assert original_closure_reproduced
    assert rec.RECORD_PATH.exists()


def test_a2_es_un_registro_sellado_del_contrato():
    stored = rec.stored()
    assert hr.record_problems(stored) == [], hr.record_problems(stored)
    block = stored["provenance"]
    assert block["record_id"] == rec.RECORD_ID
    assert block["supersedes"] is None, "es la primera representación de este cierre"
    assert block["generated_on"] == rec.GENERATED_ON


def test_a3_la_huella_del_codigo_generador_es_la_del_arbol(original_closure_reproduced):
    assert original_closure_reproduced
    block = rec.stored()["provenance"]
    assert set(block["generating_code"]) == set(rec.GENERATING_FILES)
    assert block["generating_code_fingerprint"] == hr.code_fingerprint(block["generating_code"])


def test_a4_esta_en_el_indice_con_sus_bytes_y_el_indice_no_tiene_problemas():
    index = hr.load_index(".")
    entry = index["records"].get(rec.RECORD_PATH.name)
    assert entry is not None, "el registro no está en el índice"
    assert entry["class"] == hr.VERSIONED
    assert entry["file_sha256"] == hr.file_sha256(rec.RECORD_PATH)
    assert entry["record_id"] == rec.RECORD_ID and entry["record_digest"] == rec.stored()["record_digest"]
    assert hr.index_problems(".") == [], hr.index_problems(".")


def test_a5_el_escritor_se_niega_a_sobrescribir_con_otros_bytes(tmp_path):
    target = tmp_path / "record.json"
    target.write_text("{}\n", encoding="utf-8")
    with pytest.raises(FileExistsError):
        rec.write(target)


def test_a6_ninguna_fijacion_legada_se_movio():
    index = hr.load_index(".")
    assert hr.legacy_digest(index) == index["legacy_entries_digest"]


def test_a7_el_registro_no_concede_nada():
    stored = rec.stored()
    assert stored["clinically_approved"] is False
    assert stored["C-D6_gate"]["gate_is_off_by_default"] is True
    assert stored["full_regeneration"]["violations"] == 0


def test_a8_lleva_la_integridad_y_la_coherencia_del_control_de_la_fuente():
    said = rec.stored()["full_regeneration"]
    assert said["integrity"]["every_duplicate_is_declared"] is True
    assert said["source_control_coherence"]["violations"] == 0
    assert said["source_control_coherence"]["trajectories"] == 10
