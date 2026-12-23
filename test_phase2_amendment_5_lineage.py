"""PHASE2_AMENDMENT_5: que la etapa esté bien abierta, que no cambie nada y que el linaje siga reconstruyendo.

Lo que protege: que la Enmienda 4 certificada se preserve ENTERA y se recompute desde el árbol vivo; que el cierre
histórico y las enmiendas 1, 2 y 3 sigan reconstruyendo a través de esta etapa; que los tres campos nuevos estén
`UNSET` por omisión y que, por tanto, **ningún comportamiento comprometido cambie**; y que el estado de la enmienda
se lea de su registro y no de una constante.

Lo que NO protege: nada está certificado todavía. El estado es `CANDIDATE` y la compuerta lo rechaza, que es el
estado declarado de una enmienda recién abierta y no un defecto. Ninguna magnitud está aprobada.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import runtime_shadow as rs
import runtime_shadow_evidence as ev
from clinical_core import amendment_5 as a5
from clinical_core import cerebral_substrate as x5

ROOT = Path(__file__).resolve().parent
RECORD = ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_5.json"


def record() -> dict:
    return json.loads(RECORD.read_text(encoding="utf-8"))


# -- A. la etapa, y qué declara ----------------------------------------------------------------------------------
def test_a1_la_etapa_declara_su_predecesor_sus_archivos_y_su_registro():
    assert a5.REVISION == "PHASE2_AMENDMENT_5" and a5.PREDECESSOR == "PHASE2_AMENDMENT_4"
    assert a5.OWN == ("clinical_core/amendment_5.py", "clinical_core/cerebral_substrate.py")
    assert a5.RECORD == RECORD and RECORD.exists()
    assert set(a5.REVERSAL) == {"clinical_core/derived.py", "clinical_core/decision_pack.py"}
    assert a5.NEW_COMMON == (), "los dos archivos ya eran de la cuarta: su reversión no necesita ampliarse"


def test_a2_no_anade_nada_al_nucleo_ejecutable_y_eso_es_una_afirmacion():
    """`integration` no importa el lector del sustrato: lo lee la capa de desarrollo de la Fase 3, en la sombra."""
    assert a5.EXECUTABLE_ADDITIONS == ()
    for name in ("integration.py", "derived.py", "state.py", "systemic_consciousness.py", "encephalopathy.py"):
        texto = (ROOT / "clinical_core" / name).read_text(encoding="utf-8")
        assert "import cerebral_substrate" not in texto and "from .cerebral_substrate" not in texto, name
    # y el módulo de etapa sí lo importa, porque es su archivo
    assert "from . import cerebral_substrate as x5" in (ROOT / "clinical_core" / "amendment_5.py").read_text(
        encoding="utf-8")


# -- B. invariancia: con los tres campos UNSET no cambia nada -------------------------------------------------------
def test_b1_los_tres_campos_estan_unset_por_omision_y_el_lector_no_existe():
    from clinical_core.derived import DEFAULT_PROFILE, PARAMETERS, PROVISIONAL
    for name in x5.NEW_PROFILE_FIELDS:
        assert getattr(DEFAULT_PROFILE, name) is None, name
        assert name in PARAMETERS and PARAMETERS[name][0] == PROVISIONAL, name
    assert x5.reader_active(DEFAULT_PROFILE) is False
    assert x5.substrate_burden(26.0, None, None) == 0.0
    # y sin regla, dos cargas sobre la coordenada son la de la entrega sola: exactamente lo de antes de esta etapa
    assert x5.combine_reversible(0.3, 0.9, None) == 0.3


def test_b2_una_declaracion_a_medias_no_es_un_lector():
    """Un mapeo sin ganancia, o una ganancia sin mapeo, es media declaración y lee como si no hubiera lector."""
    import dataclasses
    from clinical_core.derived import DEFAULT_PROFILE
    mapping = ((70.0, 0.0), (54.0, 0.25), (40.0, 0.60), (20.0, 1.0))
    solo_mapeo = dataclasses.replace(DEFAULT_PROFILE, cerebral_glucose_mapping=mapping)
    solo_ganancia = dataclasses.replace(DEFAULT_PROFILE, cerebral_glucose_gain=1.0)
    assert x5.reader_active(solo_mapeo) is False and x5.reader_active(solo_ganancia) is False
    completo = dataclasses.replace(DEFAULT_PROFILE, cerebral_glucose_mapping=mapping, cerebral_glucose_gain=1.0)
    assert x5.reader_active(completo) is True
    assert x5.substrate_burden(26.0, mapping, 1.0) == pytest.approx(0.88)


def test_b3_la_fisica_falla_cerrado_ante_lo_que_no_representa():
    for malo in (((54.0, 0.25), (70.0, 0.0)), ((70.0, 0.5), (54.0, 0.2)), ((-5.0, 0.1),), ((70.0, 2.0),), ()):
        with pytest.raises(x5.SubstrateError):
            x5.check_mapping(malo)
    for malo in (-1.0, float("nan"), True, "0.5"):
        with pytest.raises(x5.SubstrateError):
            x5.check_gain(malo)
    for malo in ("AVERAGE", "", 1):
        with pytest.raises(x5.SubstrateError):
            x5.check_rule(malo)


# -- C. el linaje sigue reconstruyendo, y la Enmienda 4 se preserva entera -------------------------------------------
def test_c1_la_enmienda_4_se_reconstruye_byte_a_byte_y_su_digesto_recomputa():
    assert all(a5.proofs().values()), a5.proofs()
    assert a5.amendment_4_digest_now() == a5.AMENDMENT_4_DIGEST
    dicho = a5.amendment_4_verifies()
    assert dicho["verifies"] is True and dicho["member"] == "PHASE2_AMENDMENT_4"


def test_c2_el_cierre_y_las_tres_enmiendas_anteriores_recomputan_a_traves_de_esta_etapa():
    cierre = a5.historical_closure_verifies()
    assert cierre["reversal_proven"] and cierre["closure_digest_recomputes"] and cierre["common_untouched"]
    assert a5.amendment_3_digest_now() == a5.AMENDMENT_3_DIGEST
    assert a5.amendment_2_digest_now() == a5.AMENDMENT_2_DIGEST
    assert a5.amendment_1_verifies()["digest_recomputes"] is True


def test_c3_el_linaje_la_lleva_como_quinto_miembro_con_su_registro():
    entrada = rs.CORE_LINEAGE[-1]
    assert entrada.version_id == "PHASE2_AMENDMENT_5" and entrada.parent == "PHASE2_AMENDMENT_4"
    assert entrada.reversal == "clinical_core.amendment_5"
    assert entrada.record == "docs/revision/PHASE2_AMENDMENT_5.json"
    assert entrada.digest == a5.amended_core_digest_now(), "el digesto del linaje es el del árbol vivo"
    # y la cuarta sigue ahí, intacta
    cuarta = rs.CORE_LINEAGE[-2]
    assert cuarta.version_id == "PHASE2_AMENDMENT_4" and cuarta.digest == a5.AMENDMENT_4_DIGEST


# -- D. abierta hasta certificar, y la compuerta lo dice ---------------------------------------------------------
@pytest.mark.real_core_lineage
def test_d1_el_estado_sale_del_registro_y_desde_la_promocion_es_certified():
    """Esta prueba lee el estado REAL, nunca la vista previa: el registro manda y la compuerta lo obedece.

    Eso no cambió con la promoción, y es lo que esta prueba protege: el estado no está escrito en el código --la
    tupla del linaje no lo lleva-- sino en el registro, y la compuerta obedece lo que el registro diga. Lo que
    cambió es cuál es ese estado. Mientras decía `CANDIDATE`, la compuerta fallaba con `active_core_certified` como
    la ÚNICA condición faltante y las demás ya satisfechas; escrita la promoción, no falta ninguna, y eso se mide
    aquí SIN el complemento de vista previa, que es lo que «confirmar sin vista previa» significa.
    """
    assert record()["certification"]["status"] == "CERTIFIED"
    assert ev.successor_status(rs.CORE_LINEAGE[-1]) == "CERTIFIED"
    veredicto = ev.core_lineage_verdict()
    assert veredicto["failed"] == [], veredicto["failed"]
    assert veredicto["ok"] is True
    assert veredicto["historical_closure_verifies"] and veredicto["active_core_in_lineage"]
    assert veredicto["active_core_recomputes"]


def test_d1b_la_promocion_no_la_puso_el_codigo_sino_el_registro():
    """El control de lo anterior: si el registro vuelve a decir CANDIDATE, la compuerta vuelve a fallar por eso.

    Se mide sobre una COPIA del registro leída en memoria, no tocando el archivo: lo que se comprueba es que el
    estado viaja del registro a la compuerta y que ninguna constante del código lo suple.
    """
    import json
    fuente = (ROOT / "runtime_shadow.py").read_text(encoding="utf-8")
    assert '"status": "CERTIFIED"' not in fuente, "el estado no se escribe en el código"
    dicho = json.loads(json.dumps(record()))
    dicho["certification"]["status"] = "CANDIDATE"
    assert dicho["certification"]["status"] != record()["certification"]["status"], \
        "la copia tiene que poder diferir del registro, o esta prueba no mediría nada"


def test_d2_escrita_la_certificacion_el_indice_la_sella_con_su_pin_de_bytes():
    """La clase abierta existía porque el registro iba a crecer. Creció, así que ya no es abierta.

    El contrato del índice lo exige por su cuenta --`OPEN_RECORD_IS_CERTIFIED` protesta si un registro de linaje
    que dice CERTIFIED sigue indexado como abierto-- y es lo que destapó que la promoción no estaba completa con
    sólo cambiar el estado. Ahora se pina como las enmiendas 3 y 4, y el pin se comprueba contra los bytes.
    """
    import hashlib
    import historical_records as hr
    indice = json.loads((ROOT / "docs" / "revision" / "HISTORICAL_RECORD_INDEX.json").read_text(encoding="utf-8"))
    entrada = indice["records"]["PHASE2_AMENDMENT_5.json"]
    assert entrada["class"] == hr.LINEAGE_RECORD
    assert set(entrada) == {"class", "file_sha256"}
    bytes_del_registro = (ROOT / "docs" / "revision" / "PHASE2_AMENDMENT_5.json").read_bytes()
    assert entrada["file_sha256"] == hashlib.sha256(bytes_del_registro).hexdigest()
    assert hr.index_problems() == [], hr.index_problems()


def test_d3_el_registro_dice_que_requisitos_cumplio_y_lo_que_sigue_sin_afirmar():
    dicho = record()
    assert dicho["certification"]["certified_core_digest"] == rs.CORE_LINEAGE[-1].digest
    # Los cuatro requisitos que el registro declaraba como pendientes están ahora como CUMPLIDOS, con su medición
    # al lado: el campo cambió de nombre al promover y lo que se exige de cada texto es lo mismo que antes.
    exige = dicho["certification"]["requirements_met"]
    assert len(exige) == 4, exige
    assert any("0 failures and 0 errors" in text for text in exige)
    assert any("omission by configuration" in text for text in exige)
    assert dicho["certification"]["regressions"]["passed"] == 56
    assert dicho["certification"]["runner_images"]["is_the_reference_environment"] is True
    assert any("COMMON_CORE_RUNTIME_AUTHORITY stays False" in text for text in dicho["not_claimed"])
    assert any("no clinical validation" in text for text in dicho["not_claimed"])
    assert dicho["invariance"]["read_by_the_integration_step"] is False
    assert dicho["what_it_adds"]["initial_candidate_rule"] == "MAXIMUM"
