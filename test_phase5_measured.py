"""Que las huellas que los cuatro documentos publican son las que el arnés produce hoy.

Una huella que no cuadra significa una de dos cosas, y las dos importan: o una medición cambió y el documento no, o
el documento cambió una cifra a mano. Ninguna de las dos se arregla moviendo la huella sin decir por qué.
"""
from __future__ import annotations

import pytest

from phase5_families import measured as me
from test_lineage_gate import lineage_gate  # noqa: F401


@pytest.mark.parametrize("name", me.NAMES)
def test_p5_m01_la_huella_publicada_es_la_que_el_arnes_produce(name):
    assert me.fingerprint(me.measured(name)) == me.PUBLISHED[name]


@pytest.mark.parametrize("name", me.NAMES)
def test_p5_m02_dos_corridas_de_la_misma_medicion_dan_la_misma_huella(name):
    assert me.fingerprint(me.measured(name)) == me.fingerprint(me.measured(name))


def test_p5_m03_esta_etapa_no_anade_ningun_registro_sellado():
    """Y por tanto no mueve el índice de registros históricos ni el digesto de todas sus entradas."""
    import json
    import pathlib
    assert me.ADDS_A_SEALED_RECORD is False and me.MOVES_THE_HISTORICAL_INDEX is False
    import historical_records as hr
    import test_phase3_historical_record_versioning as hv
    index = json.loads(pathlib.Path("docs/revision/HISTORICAL_RECORD_INDEX.json").read_text(encoding="utf-8"))
    assert not any("PHASE5" in str(name) for name in index["records"])
    assert hr.entries_digest(index) == hv.ALL_ENTRIES_DIGEST
    assert not list(pathlib.Path("docs/revision").glob("PHASE5*"))


def test_p5_m04_una_medicion_que_no_existe_se_rechaza_por_nombre():
    with pytest.raises(KeyError):
        me.measured("something_else")
