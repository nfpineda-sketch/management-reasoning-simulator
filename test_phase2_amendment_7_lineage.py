"""PHASE2_AMENDMENT_7: que la etapa esté bien abierta, que no cambie nada y que el linaje siga reconstruyendo.

Lo que protege: que la Enmienda 6 se preserve ENTERA y se recompute desde el árbol vivo; que el cierre histórico y
las enmiendas 1, 2, 3, 4 y 5 sigan reconstruyendo a través de esta etapa; que el campo nuevo esté `None` por omisión
y que, por tanto, **ningún comportamiento comprometido cambie**; que el mecanismo no introduzca **ninguna magnitud**;
y que el estado de la enmienda se lea de su registro y no de una constante.

Lo que NO protege: nada está certificado todavía. El estado es `CANDIDATE` y la compuerta lo rechaza, que es el
estado declarado de una enmienda recién abierta y no un defecto. Ninguna magnitud está aprobada, la regla
`arrival_impairment_provenance_rule` está **definida y no elegida**, y la recuperación y la recaída **no** están
implementadas: son el tramo siguiente del itinerario.

Por qué existe este archivo: la guarda `por_forma == esperados` de `test_phase2_amendment_3_lineage.py` deriva del
linaje un archivo por miembro. Al abrir la séptima enmienda el miembro entró en `CORE_LINEAGE` y su archivo no se
escribió, así que la guarda cayó, correctamente, sobre su propia ausencia.
"""
from __future__ import annotations

import json
from pathlib import Path

import runtime_shadow as rs
import runtime_shadow_evidence as ev
from clinical_core import amendment_7 as a7

ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_7.json"


def record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


def entry():
    """La entrada de linaje de ESTA etapa, resuelta POR SU NOMBRE y no por su posición.

    `CORE_LINEAGE[-1]` nombraría a otra etapa en cuanto se abra la octava: la prueba seguiría verde en lo que afirma,
    pero lo afirmaría de la etapa equivocada. Buscarla por nombre falla si la entrada desaparece, que es lo que estas
    pruebas deben proteger.
    """
    found = [member for member in rs.CORE_LINEAGE if member.version_id == "PHASE2_AMENDMENT_7"]
    assert len(found) == 1, [member.version_id for member in rs.CORE_LINEAGE]
    return found[0]


def test_la_etapa_esta_en_el_linaje_y_es_la_mas_nueva():
    """Está declarada, es la última y su predecesora es la sexta."""
    assert entry().version_id == "PHASE2_AMENDMENT_7"
    assert rs.CORE_LINEAGE[-1].version_id == "PHASE2_AMENDMENT_7"
    assert rs.CORE_LINEAGE[-2].version_id == "PHASE2_AMENDMENT_6"
    assert a7.REVISION == "PHASE2_AMENDMENT_7" and a7.PREDECESSOR == "PHASE2_AMENDMENT_6"


def test_el_estado_se_lee_del_registro_y_dice_candidate():
    """CANDIDATE no es un defecto: es el estado declarado de una etapa recién abierta, y la compuerta LO LEE."""
    assert record()["amendment"] == "PHASE2_AMENDMENT_7"
    assert record()["certification"]["status"] == "CANDIDATE"
    assert ev.successor_status(entry()) in (rs.CANDIDATE, rs.CERTIFIED)


def test_el_digesto_vivo_reproduce_el_del_registro():
    """El digesto del núcleo vivo se recomputa y coincide con el que la entrada declara."""
    assert a7.amended_core_digest_now() == entry().digest


def test_las_seis_anteriores_se_reconstruyen_desde_la_septima():
    """Lo que protege el linaje: cada etapa anterior se RECONSTRUYE desde la viva, no se guarda aparte."""
    for verifies in (a7.amendment_1_verifies, a7.amendment_2_verifies, a7.amendment_3_verifies,
                     a7.amendment_4_verifies, a7.amendment_5_verifies, a7.amendment_6_verifies,
                     a7.historical_closure_verifies):
        result = verifies()
        # Una lista VACIA es el resultado bueno (`touched: []` = no se toco nada), asi que `all(values())` la leeria
        # al reves: cada clave se comprueba por lo que significa.
        for key, value in result.items():
            if isinstance(value, (list, tuple, set)):
                assert len(value) == 0, (verifies.__name__, key, value)
            else:
                assert value, (verifies.__name__, key, value)


def test_la_etapa_no_introduce_ninguna_magnitud():
    """El mecanismo LEE sus cantidades; no declara ninguna nueva. Lo afirma el registro y lo comprueba el módulo."""
    assert record()["magnitudes_introduced"] in ((), [], None, 0) or len(record()["magnitudes_introduced"]) == 0
    assert a7.EXECUTABLE_ADDITIONS == ()


def test_el_campo_nuevo_esta_apagado_por_omision():
    """Por eso ningún comportamiento comprometido cambia: la regla está definida y NO elegida."""
    from clinical_core import derived as dv
    for field in a7.NEW_PROFILE_FIELDS:
        assert getattr(dv.CoreProfile(), field, None) is None, field


def test_la_reversion_de_sus_inserciones_esta_probada():
    """Las inserciones declaradas se revierten byte a byte: es lo que hace reconstruible al predecesor."""
    proofs = a7.proofs()
    assert proofs and all(proofs.values()), proofs
